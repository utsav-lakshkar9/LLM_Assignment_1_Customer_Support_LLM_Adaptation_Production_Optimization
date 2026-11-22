import pymupdf
from pathlib import Path
import os

def extract_pdf(pdf_path, output_path):
    doc = pymupdf.open(pdf_path)
    extracted_text = []
    for page_number in range(doc.page_count):
        page=doc[page_number]
        text = page.get_text("text")
        extracted_text.append(
        f"\n--- Page {page_number + 1} ---\n{text}"
        )
    Path(output_path).write_text(
    "\n".join(extracted_text),
    encoding="utf-8"
    )
    return len(doc)

root_path="./Reference_Docs"
for path in os.listdir(root_path):
    print(path)