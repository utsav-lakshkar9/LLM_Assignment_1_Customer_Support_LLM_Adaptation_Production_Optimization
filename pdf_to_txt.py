import pymupdf
from pathlib import Path
import os
from openpyxl import Workbook,load_workbook

def extract_pdf(pdf_path, output_path, wb_path):
    if pdf_path.lower().endswith('.pdf'):
        print("Path: ", pdf_path)
        doc = pymupdf.open(pdf_path)
        extracted_text = []

        for page_number in range(doc.page_count):
            page = doc[page_number]
            text = page.get_text("text")
            extracted_text.append(
                f"\n--- Page {page_number + 1} ---\n{text}"
            )

        assert doc.metadata is not None
        title = doc.metadata.get("title") or Path(pdf_path).stem
        print("Title: ", title)
        wb=load_workbook(wb_path)
        ws=wb.active
        for rows in doc.metadata:
            ws.append(rows)
        
        wb.save(wb_path)
        Path(output_path).mkdir(parents=True, exist_ok=True)

        Path(output_path, Path(pdf_path).stem + ".txt").write_text(
            title + "\n" + "\n".join(extracted_text),
            encoding="utf-8"
        )

        document_length = len(doc)
        doc.close()

        return document_length
    return 0

def main():
    root_path = "./Reference_Docs/"
    wb=Workbook()
    wb_path=root_path+"./domain_corpus/metadata.csv"
    wb.save(wb_path)
    for path in os.listdir(root_path):
        if path.lower().endswith('.pdf'):
            print("Document Length: ",
                extract_pdf(root_path + path, "./domain_corpus",wb_path))
            
if "__name__"=="__main__":
    main()