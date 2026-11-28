
import json
import hashlib
from pathlib import Path
from collections import Counter, defaultdict
from openpyxl import load_workbook


CORPUS_PATH = Path("./cleaned_corpus")
RAW_CORPUS_PATH = Path("./domain_corpus")

MIN_WORDS = 50
TARGET_WORDS = 500
UPPER_LIMIT = 750

validation_results = []


def record_result(name, condition):
    status = "PASS" if condition else "FAIL"
    message = f"[{status}] {name}"

    validation_results.append(message)
    print(message)

    return condition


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


def load_excel_statistics():
    wb = load_workbook(
        CORPUS_PATH / "corpus_statistics.xlsx",
        data_only=True,
        read_only=True
    )

    ws = wb["Corpus Statistics"]

    rows = ws.iter_rows(values_only=True)
    headers = next(rows)

    statistics = [
        dict(zip(headers, row))
        for row in rows
        if row[0] is not None
    ]

    wb.close()

    return statistics


def validate_files():
    required_files = [
        "cleaned_chunks.json",
        "rejected_chunks.json",
        "corpus_statistics.xlsx"
    ]

    return record_result(
        "Required corpus files exist",
        all(
            (CORPUS_PATH / file).is_file()
            for file in required_files
        )
    )


def validate_json_structure(cleaned, rejected):
    required_fields = {
        "source",
        "chunk_id",
        "word_count",
        "character_count",
        "text"
    }

    def valid_record(chunk, fields):
        return (
            isinstance(chunk, dict)
            and fields.issubset(chunk)
            and isinstance(chunk["source"], str)
            and isinstance(chunk["chunk_id"], int)
            and isinstance(chunk["word_count"], int)
            and isinstance(chunk["character_count"], int)
            and isinstance(chunk["text"], str)
        )

    cleaned_valid = (
        isinstance(cleaned, list)
        and all(
            valid_record(chunk, required_fields)
            for chunk in cleaned
        )
    )

    rejected_valid = (
        isinstance(rejected, list)
        and all(
            valid_record(
                chunk,
                required_fields | {"rejection_reason"}
            )
            and isinstance(chunk["rejection_reason"], str)
            for chunk in rejected
        )
    )

    record_result(
        "Cleaned JSON structure",
        cleaned_valid
    )

    record_result(
        "Rejected JSON structure",
        rejected_valid
    )

    return cleaned_valid and rejected_valid


def validate_chunk_counts(cleaned, rejected, statistics):
    original_chunks = sum(
        row["Original Chunks"]
        for row in statistics
    )

    record_result(
        "Original = Cleaned + Rejected chunks",
        original_chunks == len(cleaned) + len(rejected)
    )

    record_result(
        "Cleaned chunk count matches Excel",
        len(cleaned) == sum(
            row["English Chunks"]
            for row in statistics
        )
    )


def validate_word_counts(cleaned, rejected):
    record_result(
        "Word count validation",
        all(
            chunk["word_count"] == len(chunk["text"].split())
            for chunk in cleaned + rejected
        )
    )


def validate_character_counts(cleaned, rejected):
    record_result(
        "Character count validation",
        all(
            chunk["character_count"] == len(chunk["text"])
            for chunk in cleaned + rejected
        )
    )


def validate_chunk_lengths(cleaned):
    record_result(
        "Minimum chunk length validation",
        all(
            chunk["word_count"] >= MIN_WORDS
            for chunk in cleaned
        )
    )

    above_target = sum(
        chunk["word_count"] > TARGET_WORDS
        for chunk in cleaned
    )

    above_limit = sum(
        chunk["word_count"] > UPPER_LIMIT
        for chunk in cleaned
    )

    max_size = max(
        (chunk["word_count"] for chunk in cleaned),
        default=0
    )

    print("Maximum Cleaned Chunk Size:", max_size)
    print("Chunks Above Target:", above_target)
    print("Chunks Above Upper Limit:", above_limit)

    if above_limit > 0:
        message = (
            f"[WARN] {above_limit} chunks exceed "
            f"{UPPER_LIMIT} words"
        )
    else:
        message = (
            f"[PASS] No chunks exceed {UPPER_LIMIT} words"
        )

    validation_results.append(message)
    print(message)


def validate_empty_chunks(cleaned):
    record_result(
        "Cleaned corpus is not empty",
        len(cleaned) > 0
    )

    record_result(
        "No empty cleaned chunks",
        all(
            chunk["text"].strip()
            for chunk in cleaned
        )
    )


def validate_duplicates(cleaned):
    seen = set()
    duplicates = []

    for chunk in cleaned:
        normalized = " ".join(chunk["text"].split())

        text_hash = hashlib.sha256(
            normalized.encode("utf-8")
        ).hexdigest()

        if text_hash in seen:
            duplicates.append(chunk)
        else:
            seen.add(text_hash)

    record_result(
        "No exact duplicate chunks",
        len(duplicates) == 0
    )

    print("Exact Duplicate Chunks:", len(duplicates))


def validate_excel_statistics(cleaned, rejected, statistics):
    cleaned_by_source = defaultdict(list)
    rejected_by_source = defaultdict(list)

    for chunk in cleaned:
        cleaned_by_source[chunk["source"]].append(chunk)

    for chunk in rejected:
        rejected_by_source[chunk["source"]].append(chunk)

    excel_sources = [
        row["Document Name"]
        for row in statistics
    ]

    raw_sources = {
        file.name
        for file in RAW_CORPUS_PATH.glob("*.txt")
    }

    json_sources = (
        set(cleaned_by_source)
        | set(rejected_by_source)
    )

    record_result(
        "No duplicate document rows in Excel",
        len(excel_sources) == len(set(excel_sources))
    )

    record_result(
        "Document coverage matches raw corpus",
        set(excel_sources) == raw_sources
    )

    record_result(
        "JSON sources exist in Excel",
        json_sources.issubset(set(excel_sources))
    )

    valid = True

    for row in statistics:
        source = row["Document Name"]

        source_cleaned = cleaned_by_source[source]
        source_rejected = rejected_by_source[source]

        cleaned_text = "\n\n".join(
            chunk["text"]
            for chunk in source_cleaned
        )

        reasons = Counter(
            chunk["rejection_reason"]
            for chunk in source_rejected
        )

        checks = {
            "Original chunk count":
                row["Original Chunks"]
                == len(source_cleaned) + len(source_rejected),

            "Cleaned chunk count":
                row["English Chunks"]
                == len(source_cleaned),

            "Cleaned word count":
                row["Cleaned Word Count"]
                == len(cleaned_text.split()),

            "Cleaned character count":
                row["Cleaned Character Count"]
                == len(cleaned_text),

            "Character reduction":
                row["Character Reduction"]
                == row["Original Character Count"]
                - row["Cleaned Character Count"],

            "Length filtering":
                row["Original Chunks"]
                - row["Length Filtered Chunks"]
                == reasons["Length Filtering"],

            "Exact deduplication":
                row["Length Filtered Chunks"]
                - row["Exact Deduplicated Chunks"]
                == reasons["Exact Duplication"],

            "Near deduplication":
                row["Exact Deduplicated Chunks"]
                - row["Near Deduplicated Chunks"]
                == reasons["Near Duplication"],

            "Language filtering":
                row["Near Deduplicated Chunks"]
                - row["English Chunks"]
                == reasons["Language Filtering"]
        }

        raw_file = RAW_CORPUS_PATH / source

        if raw_file.is_file():
            raw_text = raw_file.read_text(encoding="utf-8")

            checks["Original word count"] = (
                row["Original Word Count"]
                == len(raw_text.split())
            )

            checks["Original character count"] = (
                row["Original Character Count"]
                == len(raw_text)
            )
        else:
            checks["Raw TXT exists"] = False

        for check, passed in checks.items():
            if not passed:
                valid = False
                message = f"[FAIL] {source}: {check}"
                print(message)
                validation_results.append(message)

    record_result(
        "Excel statistics reconciliation",
        valid
    )


def validate_txt_files(cleaned, statistics):
    chunks_by_source = defaultdict(list)

    for chunk in cleaned:
        chunks_by_source[chunk["source"]].append(
            chunk["text"]
        )

    expected_files = {
        row["Document Name"]
        for row in statistics
    }

    actual_files = {
        file.name
        for file in CORPUS_PATH.glob("*.txt")
        if file.name not in {
        "validation_report.txt",
        "near_duplicate_review.txt"
        }
    }

    record_result(
        "Cleaned TXT file coverage",
        expected_files == actual_files
    )

    valid = True
    empty_files = []

    for source in sorted(expected_files):
        file_path = CORPUS_PATH / source

        if not file_path.is_file():
            valid = False
            print("Missing TXT:", source)
            continue

        actual_text = file_path.read_text(
            encoding="utf-8"
        )

        expected_text = "\n\n".join(
            chunks_by_source[source]
        )

        if not actual_text.strip():
            empty_files.append(source)

        if actual_text != expected_text:
            valid = False
            message = f"[FAIL] TXT and JSON mismatch: {source}"
            print(message)
            validation_results.append(message)

    record_result(
        "Cleaned TXT and JSON consistency",
        valid
    )

    record_result(
        "No empty cleaned TXT files",
        len(empty_files) == 0
    )


def analyze_rejected_chunks(rejected):
    reasons = Counter(
        chunk["rejection_reason"]
        for chunk in rejected
    )

    print("\n========== REJECTION SUMMARY ==========")

    expected_reasons = [
        "Length Filtering",
        "Exact Duplication",
        "Near Duplication",
        "Language Filtering"
    ]

    for reason in expected_reasons:
        message = f"{reason}: {reasons[reason]}"
        print(message)
        validation_results.append(message)

    record_result(
        "Valid rejection categories",
        set(reasons).issubset(expected_reasons)
    )


def review_language_rejections(rejected):
    print("\n========== LANGUAGE REJECTIONS ==========")

    language_rejected = [
        chunk for chunk in rejected
        if chunk["rejection_reason"] == "Language Filtering"
    ]

    for index, chunk in enumerate(language_rejected, 1):
        print("Rejected Chunk:", index)
        print("Source:", chunk["source"])
        print("Word Count:", chunk["word_count"])
        print("Preview:", chunk["text"][:300])
        print("-" * 80)

    print(
        "Total Language Rejected Chunks:",
        len(language_rejected)
    )

    validation_results.append(
        f"Language rejected chunks requiring review: "
        f"{len(language_rejected)}"
    )


def generate_corpus_summary(cleaned, rejected, statistics):
    original_chunks = sum(
        row["Original Chunks"]
        for row in statistics
    )

    original_words = sum(
        row["Original Word Count"]
        for row in statistics
    )

    cleaned_words = sum(
        chunk["word_count"]
        for chunk in cleaned
    )

    original_characters = sum(
        row["Original Character Count"]
        for row in statistics
    )

    cleaned_characters = sum(
        row["Cleaned Character Count"]
        for row in statistics
    )

    retention_rate = (
        len(cleaned) / original_chunks * 100
        if original_chunks else 0
    )

    rejection_rate = (
        len(rejected) / original_chunks * 100
        if original_chunks else 0
    )

    word_reduction = (
        (original_words - cleaned_words)
        / original_words * 100
        if original_words else 0
    )

    character_reduction = (
        (original_characters - cleaned_characters)
        / original_characters * 100
        if original_characters else 0
    )

    summary = [
        f"Total Documents: {len(statistics)}",
        f"Original Chunks: {original_chunks}",
        f"Cleaned Chunks: {len(cleaned)}",
        f"Rejected Chunks: {len(rejected)}",
        f"Retention Rate: {retention_rate:.2f}%",
        f"Rejection Rate: {rejection_rate:.2f}%",
        f"Original Words: {original_words}",
        f"Cleaned Words: {cleaned_words}",
        f"Word Reduction: {word_reduction:.2f}%",
        f"Original Characters: {original_characters}",
        f"Cleaned Characters: {cleaned_characters}",
        f"Character Reduction: {character_reduction:.2f}%"
    ]

    print("\n========== CORPUS SUMMARY ==========")

    for message in summary:
        print(message)

    validation_results.extend([
        "",
        "========== CORPUS SUMMARY ==========",
        *summary
    ])


def generate_validation_report():
    passed = sum(
        result.startswith("[PASS]")
        for result in validation_results
    )

    failed = sum(
        result.startswith("[FAIL]")
        for result in validation_results
    )

    warnings = sum(
        result.startswith("[WARN]")
        for result in validation_results
    )

    final_summary = [
        "",
        "========== FINAL VALIDATION RESULT ==========",
        f"Passed Checks: {passed}",
        f"Failed Checks: {failed}",
        f"Warnings: {warnings}"
    ]

    if failed == 0:
        final_summary.append(
            "All automated validation checks passed."
        )
    else:
        final_summary.append(
            "Validation failed. Review the failed checks."
        )

    final_summary.append(
        "Manual corpus quality review is still required."
    )

    validation_results.extend(final_summary)

    report_path = CORPUS_PATH / "validation_report.txt"

    report_path.write_text(
        "\n".join(validation_results),
        encoding="utf-8"
    )

    for message in final_summary:
        print(message)

    print("\nValidation Report:", report_path)

    return failed == 0


def main():
    validation_results.clear()

    print("========== CORPUS VALIDATION ==========\n")

    if not validate_files():
        raise SystemExit("Required corpus files are missing.")

    try:
        cleaned, rejected = load_json_files()
        statistics = load_excel_statistics()

        if validate_json_structure(cleaned, rejected):
            validate_chunk_counts(
                cleaned, rejected, statistics
            )

            validate_word_counts(cleaned, rejected)
            validate_character_counts(cleaned, rejected)
            validate_chunk_lengths(cleaned)
            validate_empty_chunks(cleaned)
            validate_duplicates(cleaned)

            validate_excel_statistics(
                cleaned, rejected, statistics
            )

            validate_txt_files(cleaned, statistics)

            analyze_rejected_chunks(rejected)
            review_language_rejections(rejected)

            generate_corpus_summary(
                cleaned, rejected, statistics
            )

    except Exception as error:
        message = f"[FAIL] Validation error: {error}"
        validation_results.append(message)
        print(message)

    if not generate_validation_report():
        raise SystemExit(1)


if __name__ == "__main__":
    main()
