from pathlib import Path
from openpyxl import Workbook, load_workbook
import os
import re
import unicodedata
import hashlib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from langdetect import detect, DetectorFactory
from langdetect.lang_detect_exception import LangDetectException
import json
from collections import Counter # Collect rejected chunks
DetectorFactory.seed = 42

NEAR_DUPLICATE_EXCLUSIONS = {"AWS support-ug.txt": {744,746},"ec2-ug.txt": {197,1581,1850,2083,2085,2102,2420,2425,3114,3138,3147,3955}}

def normalize_text(text):    
    cleaned = unicodedata.normalize("NFC", text) # Unicode normalization    
    cleaned = "".join(ch for ch in cleaned if unicodedata.category(ch)[0] != "C" or ch in "\n\t")  # Remove control and zero-width characters    
    cleaned = re.sub(r'[ \t]+$', '', cleaned, flags=re.MULTILINE) # Remove trailing spaces while preserving indentation    
    cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)    # Collapse 3+ newlines into 2    
    cleaned = re.sub(r"(?<=[a-zA-Z])-\n(?=[a-z])","",cleaned) # Repair words split across lines by PDF extraction
    return cleaned.strip()

def remove_noise(text):
    patterns = [
    r"(?im)^[ \t]*Skip to content[ \t]*$",
    r"(?im)^[ \t]*Search[ \t]*$",
    r"(?im)^[ \t]*Go[ \t]*$",
    r"(?im)^[ \t]*Was this information helpful\?[ \t]*$",
    r"(?im)^[ \t]*Ubuntu Server documentation[ \t]*$",
    r"(?im)^[ \t]*Ubuntu documentation[ \t]*$",    
    r"(?m)^.*(?:\.[ \t]*){5,}.*$", # Table of contents entries with dotted leaders
    r"(?im)^[ \t]*Contents[ \t]*$", # Standalone Contents heading
    # Cisco handbook headers
    r"(?im)^[ \t]*Internetworking Troubleshooting Handbook, Second Edition[ \t]*$",
    # Publication identifier
    r"(?m)^[ \t]*1-58705-005-6[ \t]*$",
    # Cisco page numbers
    r"(?m)^[ \t]*7-\d+[ \t]*$",
    # Repeated chapter number
    r"(?im)^[ \t]*Chapter 7[ \t]*$"
    
    ]
    for pattern in patterns:
        text = re.sub(pattern, "", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()

def chunk_text(text, chunk_size=500):
    paragraphs = re.split(r"\n\s*\n", text)
    chunks = []
    current_chunk = []
    current_size = 0
    for paragraph in paragraphs:
        size = len(paragraph.split())
        if current_chunk and current_size + size > chunk_size:
            chunks.append("\n\n".join(current_chunk))
            current_chunk = []
            current_size = 0
        current_chunk.append(paragraph)
        current_size += size
    if current_chunk:
        chunks.append("\n\n".join(current_chunk))
    print("Total Chunks:", len(chunks))
    print("Maximum Chunk Size:",max((len(chunk.split()) for chunk in chunks),default=0))
    print("Chunks Above Target:",sum(len(chunk.split()) > 500 for chunk in chunks))
    print("Chunks Above Upper Limit:",sum(len(chunk.split()) > 750 for chunk in chunks))
    return chunks

def length_filter(chunks, min_words=50):
    return [chunk for chunk in chunks if len(chunk.split()) >= min_words]

def exact_deduplication(chunks, seen):
    unique_chunks = []
    for chunk in chunks:
        normalized = " ".join(chunk.split())
        text_hash = hashlib.sha256(
            normalized.encode("utf-8")
        ).hexdigest()
        if text_hash not in seen:
            seen.add(text_hash)
            unique_chunks.append(chunk)
    return unique_chunks


def near_deduplication(chunks, source, threshold=0.90):
    if len(chunks) < 2:
        return chunks
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(chunks)
    retained_indices = []
    protected_indices = []
    excluded_pages = NEAR_DUPLICATE_EXCLUSIONS.get(source, set())
    for i in range(len(chunks)):        
        page_match = re.search(r"--- Page (\d+) ---", chunks[i]) # Extract the first page marker from the chunk
        first_page = (int(page_match.group(1)) if page_match else None)        
        if first_page in excluded_pages: # Protect manually reviewed relevant chunks
            protected_indices.append(i)
            print(f"[PROTECTED] {source} | "f"Page: {first_page} | "f"Words: {len(chunks[i].split())}")
            continue        
        if not retained_indices: # Existing near-duplicate logic
            retained_indices.append(i)
            continue
        similarities = cosine_similarity(matrix[i],matrix[retained_indices]).ravel()
        if similarities.max() < threshold:
            retained_indices.append(i)
    final_indices = sorted(retained_indices + protected_indices) # Combine protected and normally retained chunks
    print("Protected Chunks:", len(protected_indices))
    return [chunks[i] for i in final_indices]

def language_filter(chunks):
    english_chunks = []
    rejected_chunks = []
    for chunk in chunks:
        try:
            if detect(chunk) == "en":
                english_chunks.append(chunk)
            else:
                rejected_chunks.append(chunk)
        except LangDetectException:
            rejected_chunks.append(chunk)
    return english_chunks, rejected_chunks

def create_chunk_records(chunks, source, reason=None):
    records = []
    for index, chunk in enumerate(chunks):
        record = {
            "source": source,
            "chunk_id": index + 1,
            "word_count": len(chunk.split()),
            "character_count": len(chunk),
            "text": chunk
        }
        if reason is not None:
            record["rejection_reason"] = reason
        records.append(record)
    return records

def corpus_cleaning(text_path, output_path, wb_path, seen, all_cleaned_chunks, all_rejected_chunks):
    with open(text_path, "r", encoding="utf-8") as file:
        text = file.read()
        normalized_text=normalize_text(text)
        pure_text=remove_noise(normalized_text)
        chunks=chunk_text(pure_text)
        for index, chunk in enumerate(chunks):
                if len(chunk.split()) > 500:
                    print("Document:", Path(text_path).name)
                    print("Chunk Number:", index + 1)
                    print("Word Count:", len(chunk.split()))
                    print("Preview:", chunk[:300])
                    print("-" * 50)
        source = Path(text_path).name
        length_filtered = length_filter(chunks)
        exact_deduplicated_chunks = exact_deduplication(length_filtered, seen)
        near_deduplicated_chunks = near_deduplication(exact_deduplicated_chunks, source)
        cleaned, language_rejected = language_filter(near_deduplicated_chunks)
        cleaned_text = "\n\n".join(cleaned)
        length_rejected = list((Counter(chunks)-Counter(length_filtered)).elements())
        exact_rejected = list((Counter(length_filtered)-Counter(exact_deduplicated_chunks)).elements())
        near_rejected = list((Counter(exact_deduplicated_chunks)-Counter(near_deduplicated_chunks)).elements())        
        all_cleaned_chunks.extend(create_chunk_records(cleaned, source)) # Collect cleaned chunks    
        all_rejected_chunks.extend(create_chunk_records(length_rejected, source, "Length Filtering")) # Collect length-rejected chunks        
        all_rejected_chunks.extend(create_chunk_records(exact_rejected, source, "Exact Duplication")) # Collect exact duplicates        
        all_rejected_chunks.extend(create_chunk_records(near_rejected, source, "Near Duplication")) # Collect near duplicates        
        all_rejected_chunks.extend(create_chunk_records(language_rejected, source, "Language Filtering")) # Collect language-rejected chunks
    wb = load_workbook(wb_path)
    ws = wb.active

    ws.append([
    Path(text_path).name,
    len(text.split()),
    len(normalized_text.split()),
    len(pure_text.split()),
    len(chunks),
    len(length_filtered),
    len(exact_deduplicated_chunks),
    len(near_deduplicated_chunks),
    len(cleaned),
    len(chunks) - len(cleaned),
    len(cleaned_text.split()),
    len(text),
    len(cleaned_text),
    len(text) - len(cleaned_text)
    ])

    wb.save(wb_path)
    wb.close()
    Path(output_path).mkdir(parents=True, exist_ok=True)
    Path(output_path, Path(text_path).name).write_text(cleaned_text,encoding="utf-8")
    print("Cleaned:", Path(text_path).name)

def main():
    files_path = "./domain_corpus/"
    Path("./cleaned_corpus").mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb_path = "./cleaned_corpus/corpus_statistics.xlsx"
    ws = wb.active
    ws.title = "Corpus Statistics"
    ws.append([
    "Document Name",
    "Original Word Count",
    "Normalized Word Count",
    "Noise Removed Word Count",
    "Original Chunks",
    "Length Filtered Chunks",
    "Exact Deduplicated Chunks",
    "Near Deduplicated Chunks",
    "English Chunks",
    "Rejected Chunks",
    "Cleaned Word Count",
    "Original Character Count",
    "Cleaned Character Count",
    "Character Reduction"
    ])
    wb.save(wb_path)
    wb.close()
    seen = set()

    all_cleaned_chunks = []
    all_rejected_chunks = []

    for path in sorted(os.listdir(files_path)):
        if path.lower().endswith(".txt"):
            corpus_cleaning(files_path+path,"./cleaned_corpus",wb_path,seen,all_cleaned_chunks,all_rejected_chunks)

    # Generate cleaned chunks JSON
    with open("./cleaned_corpus/cleaned_chunks.json","w",encoding="utf-8") as file:
        json.dump(all_cleaned_chunks,file,indent=4,ensure_ascii=False)

    # Generate rejected chunks JSON
    with open("./cleaned_corpus/rejected_chunks.json","w",encoding="utf-8") as file:
        json.dump(all_rejected_chunks,file,indent=4,ensure_ascii=False)

    print("\nFinal Corpus Statistics")
    print("Total Cleaned Chunks:", len(all_cleaned_chunks))
    print("Total Rejected Chunks:", len(all_rejected_chunks))
    print("Total Original Chunks:",len(all_cleaned_chunks) + len(all_rejected_chunks))
    print("\nJSON files generated successfully.")
    rejection_statistics = Counter(chunk["rejection_reason"]for chunk in all_rejected_chunks)
    print("\nRejection Statistics")
    for reason, count in rejection_statistics.items():
        print(f"{reason}: {count}")

if __name__ == "__main__":
    main()