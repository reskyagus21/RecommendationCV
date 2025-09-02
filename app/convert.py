from pathlib import Path
import pdfplumber
import json

def pdf_to_text(file) -> str:

    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text.strip()

def folder_pdf_to_json(folder_path:str,output_json_path:str):

    folder = Path(folder_path)
    if not folder.is_dir():
        raise ValueError ("Folder Tidak ditemukan")
    
    output_json_path = Path(output_json_path)

    all_pdf = []
    for pdf_file in folder.glob("*.pdf"):
        with open(pdf_file,"rb")as f:
            text = pdf_to_text(f)
        all_pdf.append({
            "filename":pdf_file.name,
            "context" :text
        })
    
    with open(output_json_path, "w", encoding="utf-8") as json_file:
        json.dump(all_pdf, json_file, ensure_ascii=False, indent=4)

    return {"folder": folder.name, "json_file": str(output_json_path), "total_files": len(all_pdf)}