from fastapi import FastAPI, File, UploadFile,Form,HTTPException
from fastapi.responses import JSONResponse
import traceback
from pathlib import Path
from app.convert import folder_pdf_to_json
from app.qualification import load_qualifications
from app.seleksi import screen_cv
import shutil

app = FastAPI()

UPLOAD_DIR = Path("dokument/pdf")
UPLOAD_DIR.mkdir(exist_ok=True)
JSON_DIR = Path("dokument/json")
JSON_DIR.mkdir(exist_ok=True)
SELECTED_DIR = Path("dokument/terpilih")
SELECTED_DIR.mkdir(exist_ok=True)

@app.post("/convert")
async def upload_and_convert(files: list[UploadFile] = File(...)):
    result = []
    try:
        for file in files:
            if not file.filename.endswith(".pdf"):
                continue
            save_path = UPLOAD_DIR / file.filename
            with open(save_path, "wb") as f:
                f.write(await file.read())
            
        json_file = JSON_DIR/"dataCV.json"
        result = folder_pdf_to_json(str(UPLOAD_DIR),str(json_file))

        return {"message": "PDF berhasil disimpan dan dikonversi", "result": result}

    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)
    
@app.post("/qualifications")
async def upload_qualification(
    files: list[UploadFile] = File(None),
    qualification_text: str = Form(None)
):
    try:
        qualifications = []

        if files:
            for file in files:
                ext = file.filename.split(".")[-1].lower()
                if ext in ["txt", "json", "pdf"]:  
                    qualifications.extend(
                        load_qualifications(file=file.file, output_path=JSON_DIR/"qualification.json")
                    )
                else:
                    raise HTTPException(status_code=400, detail=f"Format file {ext} tidak didukung")

        if qualification_text:
            qualifications.extend(
                load_qualifications(text_area=qualification_text, output_path=JSON_DIR/"qualification.json")
            )

        return {
            "message": "File berhasil disimpan",
            "json_file": str(JSON_DIR / "qualification.json"),
            "total_qualifications": len(qualifications)
        }

    except Exception as e:
        return JSONResponse(content={"error": str(e)}, status_code=500)


@app.post("/result")
def rekomendasi_cv(top_n: int = 3):  
    try:
        path_qualif = "dokument/json/qualification.json"
        cv_qualif = "dokument/json/dataCV.json"
        result = screen_cv(path_qualif, cv_qualif, model="llama3.2:3b")

        selected_files = []

        top_candidates = result["ranking"][:top_n]

        for candidate in top_candidates:
            filename = candidate["filename"]
            source_file = UPLOAD_DIR / filename
            dest_file = SELECTED_DIR / filename

            if source_file.exists():
                shutil.copy(source_file, dest_file)
                selected_files.append(str(dest_file))

        return {
            "ranking": result["ranking"],
            "recommended": result["recommended"],  
            "selected_files": selected_files       
        }

    except Exception as e:
        print("=== ERROR di FastAPI /result ===")
        traceback.print_exc()
        print("===============================")
        raise HTTPException(status_code=500, detail=str(e))
