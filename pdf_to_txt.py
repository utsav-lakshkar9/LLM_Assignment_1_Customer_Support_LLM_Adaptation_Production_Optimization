import pymupdf
from pathlib import Path
import os
from openpyxl import Workbook, load_workbook
pymupdf.TOOLS.mupdf_display_errors(False)

def extract_pdf(pdf_path, output_path, wb_path):
    if pdf_path.lower().endswith('.pdf'):
        #print("Path: ", pdf_path)
        doc = pymupdf.open(pdf_path)
        extracted_text = []
        word_count = 0
        character_count = 0
        empty_pages = 0
        
        for page_number in range(doc.page_count):
            page = doc[page_number]
            text = page.get_text("text")
            word_count += len(str(text).split())
            character_count += len(text)

            if not str(text).strip():
                empty_pages += 1
                
            extracted_text.append(
                f"\n--- Page {page_number + 1} ---\n{text}"
            )

        metadata = doc.metadata or {}
        title = metadata.get("title") or Path(pdf_path).stem
        #print("Title: ", title)
        #for i in metadata.keys():
        #    print(i)
        
        wb = load_workbook(wb_path)
        ws = wb.active

        ws.append([
            Path(pdf_path).name,
            title,
            metadata.get("author"),
            metadata.get("subject"),
            metadata.get("keywords"),
            metadata.get("format"),
            metadata.get("creator"),
            metadata.get("producer"),
            metadata.get("creationDate"),
            metadata.get("modDate"),
            metadata.get("trapped"),
            metadata.get("encryption"),
            doc.page_count,
            word_count,
            character_count,
            empty_pages
        ])

        wb.save(wb_path)
        wb.close()

        Path(output_path).mkdir(parents=True, exist_ok=True)

        Path(output_path, Path(pdf_path).stem + ".txt").write_text(
            title + "\n" + "\n".join(extracted_text),
            encoding="utf-8"
        )

        #document_length = len(doc)
        doc.close()        


def main():
    root_path = "./Reference_Docs/"

    Path("./domain_corpus").mkdir(parents=True, exist_ok=True)

    wb = Workbook()
    wb_path = "./domain_corpus/metadata.xlsx"

    ws = wb.active
    ws.title = "Metadata"

    ws.append([
        "Document Name",
        "Title",
        "Author",
        "Subject",
        "Keywords",
        "Format",
        "Creator",
        "Producer",
        "Creation Date",
        "Modification Date",
        "Trapped",
        "Encryption",
        "Page Count",
        "Word Count",
        "Character Count",
        "Empty Pages"
    ])

    wb.save(wb_path)
    wb.close()

    for path in os.listdir(root_path):
        if path.lower().endswith('.pdf'):
            extract_pdf(root_path + path,"./domain_corpus", wb_path)

if __name__ == "__main__":
    main()