from pathlib import Path
from openpyxl import Workbook, load_workbook
import os

def corpus_cleaning(text_path, output_path, wb_path):
    
    wb = load_workbook(wb_path)
    ws = wb.active    
    
    wb.save(wb_path)
    wb.close()
    
    Path(output_path).mkdir(parents=True, exist_ok=True)

def main():
    files_path="./domain_corpus/"
    
    Path("./cleaned_corpus").mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb_path = "./cleaned_corpus/corpus_statistics.xlsx"

    ws = wb.active
    ws.title = "Corpus Statistics"
    
    wb.save(wb_path)
    wb.close()
    
    for path in os.listdir(files_path):
        corpus_cleaning(files_path + path,"./cleaned_corpus", wb_path)
    
if __name__=="__main__":
    main()