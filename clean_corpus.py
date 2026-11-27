from pathlib import Path
from openpyxl import Workbook, load_workbook
import os
import re
import unicodedata


def corpus_cleaning(text_path, output_path, wb_path):
    with open(text_path, "r", encoding="utf-8") as file:
        text = file.read()

        # Unicode normalization
        cleaned = unicodedata.normalize("NFC", text)

        # Remove control and zero-width characters
        cleaned = "".join(
            ch for ch in cleaned
            if unicodedata.category(ch)[0] != "C"
            or ch in "\n\t"
        )

        # Remove trailing spaces while preserving indentation
        cleaned = re.sub(
            r'[ \t]+$', '', cleaned, flags=re.MULTILINE
        )

        # Collapse 3+ newlines into 2
        cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)

        cleaned_v1 = cleaned.strip()

    wb = load_workbook(wb_path)
    ws = wb.active

    ws.append([
        Path(text_path).name,
        len(text.split()),
        len(cleaned_v1.split()),
        len(text),
        len(cleaned_v1),
        len(text) - len(cleaned_v1)
    ])

    wb.save(wb_path)
    wb.close()

    Path(output_path).mkdir(parents=True, exist_ok=True)

    Path(output_path, Path(text_path).name).write_text(
        cleaned_v1,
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