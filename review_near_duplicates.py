
import json
import re
from pathlib import Path
from collections import defaultdict, Counter
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


CORPUS_PATH = Path("./cleaned_corpus")
SIMILARITY_THRESHOLD = 0.90
TOP_MATCHES = 3


def load_json_files():
    with open(
        CORPUS_PATH / "cleaned_chunks.json",
        "r", encoding="utf-8"
    ) as file:
        cleaned = json.load(file)

    with open(
        CORPUS_PATH / "rejected_chunks.json",
        "r", encoding="utf-8"
    ) as file:
        rejected = json.load(file)

    return cleaned, rejected


def extract_page_numbers(text):
    pages = re.findall(
        r"--- Page (\d+) ---",
        text
    )

    return list(dict.fromkeys(
        int(page) for page in pages
    ))


def group_by_source(chunks):
    grouped = defaultdict(list)

    for chunk in chunks:
        grouped[chunk["source"]].append(chunk)

    return grouped


def find_near_duplicate_matches(cleaned, rejected):
    cleaned_by_source = group_by_source(cleaned)

    near_duplicates = [
        chunk for chunk in rejected
        if chunk["rejection_reason"] == "Near Duplication"
    ]

    rejected_by_source = group_by_source(near_duplicates)

    # Language-rejected chunks were also present
    # during the original near-deduplication stage.
    language_rejected = [
        chunk for chunk in rejected
        if chunk["rejection_reason"] == "Language Filtering"
    ]

    language_by_source = group_by_source(language_rejected)

    review_results = []

    for source, rejected_chunks in rejected_by_source.items():

        retained_chunks = cleaned_by_source[source]
        language_chunks = language_by_source[source]

        # Reconstruct the documents used to fit
        # TF-IDF during near-deduplication.
        corpus_chunks = (
            retained_chunks
            + rejected_chunks
            + language_chunks
        )

        corpus_texts = [
            chunk["text"]
            for chunk in corpus_chunks
        ]

        vectorizer = TfidfVectorizer(
            ngram_range=(1, 2)
        )

        vectorizer.fit(corpus_texts)

        print("\nDocument:", source)
        print("Retained Chunks:", len(retained_chunks))
        print("Near Duplicate Chunks:", len(rejected_chunks))

        if not retained_chunks:
            for rejected_chunk in rejected_chunks:
                review_results.append({
                    "source": source,
                    "rejected_chunk_id": rejected_chunk["chunk_id"],
                    "rejected_word_count": rejected_chunk["word_count"],
                    "rejected_pages": extract_page_numbers(
                        rejected_chunk["text"]
                    ),
                    "rejected_text": rejected_chunk["text"],
                    "best_similarity": None,
                    "review_status": "No Retained Candidates",
                    "matches": []
                })

            continue

        retained_matrix = vectorizer.transform([
            chunk["text"]
            for chunk in retained_chunks
        ])

        rejected_matrix = vectorizer.transform([
            chunk["text"]
            for chunk in rejected_chunks
        ])

        similarity_matrix = cosine_similarity(
            rejected_matrix,
            retained_matrix
        )

        for index, rejected_chunk in enumerate(rejected_chunks):

            similarities = similarity_matrix[index]

            top_indices = similarities.argsort()[
                ::-1
            ][:TOP_MATCHES]

            matches = []

            for rank, match_index in enumerate(
                top_indices, start=1
            ):
                matched_chunk = retained_chunks[match_index]

                similarity = float(
                    similarities[match_index]
                )

                matches.append({
                    "rank": rank,
                    "matched_chunk_id": matched_chunk["chunk_id"],
                    "similarity_score": round(similarity, 6),
                    "above_threshold": (
                        similarity >= SIMILARITY_THRESHOLD
                    ),
                    "matched_word_count": matched_chunk["word_count"],
                    "matched_pages": extract_page_numbers(
                        matched_chunk["text"]
                    ),
                    "matched_text": matched_chunk["text"]
                })

            best_similarity = float(
                similarities[top_indices[0]]
            )

            review_status = (
                "Match Above Threshold"
                if best_similarity >= SIMILARITY_THRESHOLD
                else "Manual Review Required"
            )

            review_results.append({
                "source": source,
                "rejected_chunk_id": rejected_chunk["chunk_id"],
                "rejected_word_count": rejected_chunk["word_count"],
                "rejected_pages": extract_page_numbers(
                    rejected_chunk["text"]
                ),
                "rejected_text": rejected_chunk["text"],
                "best_similarity": round(best_similarity, 6),
                "review_status": review_status,
                "matches": matches
            })

            print(
                f"Rejected Chunk {rejected_chunk['chunk_id']} "
                f"-> Retained Chunk "
                f"{matches[0]['matched_chunk_id']} "
                f"| Similarity: {best_similarity:.4f}"
            )

    return review_results


def generate_json_report(review_results):
    report_path = (
        CORPUS_PATH / "near_duplicate_review.json"
    )

    with open(
        report_path,
        "w", encoding="utf-8"
    ) as file:
        json.dump(
            review_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nJSON Report:", report_path)


def generate_text_report(review_results):
    report_path = (
        CORPUS_PATH / "near_duplicate_review.txt"
    )

    lines = [
        "========== NEAR DUPLICATE REVIEW ==========",
        f"Similarity Threshold: {SIMILARITY_THRESHOLD}",
        f"Top Matches: {TOP_MATCHES}",
        f"Total Rejected Chunks: {len(review_results)}",
        ""
    ]

    for index, result in enumerate(
        review_results, start=1
    ):
        lines.extend([
            "=" * 80,
            f"REVIEW RECORD: {index}",
            f"Source: {result['source']}",
            f"Rejected Chunk ID: {result['rejected_chunk_id']}",
            f"Rejected Pages: {result['rejected_pages']}",
            f"Rejected Word Count: {result['rejected_word_count']}",
            f"Best Similarity: {result['best_similarity']}",
            f"Review Status: {result['review_status']}",
            "",
            "REJECTED CHUNK:",
            "-" * 80,
            result["rejected_text"],
            ""
        ])

        for match in result["matches"]:
            lines.extend([
                "-" * 80,
                f"MATCH RANK: {match['rank']}",
                f"Matched Chunk ID: {match['matched_chunk_id']}",
                f"Matched Pages: {match['matched_pages']}",
                f"Similarity Score: {match['similarity_score']}",
                f"Above Threshold: {match['above_threshold']}",
                f"Matched Word Count: {match['matched_word_count']}",
                "",
                "RETAINED CHUNK:",
                match["matched_text"],
                ""
            ])

    report_path.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print("Text Report:", report_path)


def generate_summary(review_results):
    status_counts = Counter(
        result["review_status"]
        for result in review_results
    )

    source_counts = Counter(
        result["source"]
        for result in review_results
    )

    print("\n========== REVIEW SUMMARY ==========")

    print("Total Near Duplicate Chunks:", len(review_results))

    print("\nDocument-wise Distribution:")

    for source, count in source_counts.items():
        print(f"{source}: {count}")

    print("\nReview Status:")

    for status in [
        "Match Above Threshold",
        "Manual Review Required",
        "No Retained Candidates"
    ]:
        print(f"{status}: {status_counts[status]}")

    similarities = [
        result["best_similarity"]
        for result in review_results
        if result["best_similarity"] is not None
    ]

    if similarities:
        print(
            "\nMinimum Best Similarity:",
            round(min(similarities), 4)
        )

        print(
            "Maximum Best Similarity:",
            round(max(similarities), 4)
        )

        print(
            "Average Best Similarity:",
            round(
                sum(similarities) / len(similarities),
                4
            )
        )


def main():
    cleaned, rejected = load_json_files()

    review_results = find_near_duplicate_matches(
        cleaned, rejected
    )

    generate_json_report(review_results)
    generate_text_report(review_results)
    generate_summary(review_results)

    print("\nNear duplicate review completed.")


if __name__ == "__main__":
    main()
