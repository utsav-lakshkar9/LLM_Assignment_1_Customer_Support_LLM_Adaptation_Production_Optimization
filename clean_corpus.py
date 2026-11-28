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
DetectorFactory.seed = 42

def normalize_text(text):    
    cleaned = unicodedata.normalize("NFC", text) # Unicode normalization    
    cleaned = "".join(ch for ch in cleaned if unicodedata.category(ch)[0] != "C" or ch in "\n\t")  # Remove control and zero-width characters    
    cleaned = re.sub(r'[ \t]+$', '', cleaned, flags=re.MULTILINE) # Remove trailing spaces while preserving indentation    
    cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)    # Collapse 3+ newlines into 2
    return cleaned.strip()

def remove_noise(text):
    patterns = [
        r"(?im)^\s*Skip to content\s*$",
        r"(?im)^\s*Search\s*$",
        r"(?im)^\s*Go\s*$",
        r"(?im)^\s*Was this information helpful\?\s*$"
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
    return chunks

def length_filter(chunks, min_words=50):
    return [chunk for chunk in chunks if len(chunk.split()) >= min_words]

def exact_deduplication(chunks):
    seen = set()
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

def near_deduplication(chunks, threshold=0.90):
    if len(chunks) < 2:
        return chunks
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    matrix = vectorizer.fit_transform(chunks)
    retained_indices = []
    for i in range(len(chunks)):
        if not retained_indices:
            retained_indices.append(i)
            continue
        similarities = cosine_similarity(matrix[i],matrix[retained_indices]).ravel()
        if similarities.max() < threshold:
            retained_indices.append(i)
    return [chunks[i] for i in retained_indices]

def language_filter(chunks):
    english_chunks = []
    for chunk in chunks:
        try:
            if detect(chunk) == "en":
                english_chunks.append(chunk)
        except LangDetectException:
            continue
    return english_chunks

def corpus_cleaning(text_path, output_path, wb_path):
    with open(text_path, "r", encoding="utf-8") as file:
        text = file.read()
        normalized_text=normalize_text(text)
        pure_text=remove_noise(normalized_text)
        chunks=chunk_text(pure_text)
        length_filtered=length_filter(chunks)
        exact_deduplicated_chunks=exact_deduplication(length_filtered)
        near_deduplicated_chunks=near_deduplication(exact_deduplicated_chunks)
        cleaned=language_filter(near_deduplicated_chunks)
    cleaned_text="".join(i for i in cleaned)
    wb = load_workbook(wb_path)
    ws = wb.active

    ws.append([
        Path(text_path).name,
        len(text.split()),
        len(cleaned),
        len(text),
        len(cleaned_text),
        len(text) - len(cleaned_text)
    ])

    wb.save(wb_path)
    wb.close()

    Path(output_path).mkdir(parents=True, exist_ok=True)

    Path(output_path, Path(text_path).name).write_text(
        cleaned_text,
        encoding="utf-8"
    )

    print("Cleaned:", Path(text_path).name)


def main():
    files_path = "./domain_corpus/"

    Path("./cleaned_corpus").mkdir(
        parents=True, exist_ok=True
    )

    wb = Workbook()
    wb_path = "./cleaned_corpus/corpus_statistics.xlsx"

    ws = wb.active
    ws.title = "Corpus Statistics"

    ws.append([
        "Document Name",
        "Original Word Count",
        "Cleaned Word Count",
        "Original Character Count",
        "Cleaned Character Count",
        "Character Reduction"
    ])

    wb.save(wb_path)
    wb.close()

    for path in os.listdir(files_path):
        if path.lower().endswith(".txt"):
            corpus_cleaning(
                files_path + path,
                "./cleaned_corpus",
                wb_path
            )


if __name__ == "__main__":
    main()