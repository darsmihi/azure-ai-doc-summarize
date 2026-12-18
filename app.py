import os
import shutil
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException
from summarizer import summarize_pdf

app = FastAPI(title="AI Document Summarizer API")

@app.get("/")
def health_check():
    return {"status": "healthy", "message": "AI Summarizer API is running"}

@app.post("/summarize")
async def summarize_document(file: UploadFile = File(...)):
    # 1. Check that the uploaded file is actually a PDF
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    # 2. Save the uploaded file temporarily so pypdf can read it
    temp_path = ""
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as temp_file:
            shutil.copyfileobj(file.file, temp_file)
            temp_path = temp_file.name

        # 3. Call your existing summarizer function!
        summary = summarize_pdf(temp_path)
        return {
            "filename": file.filename,
            "summary": summary
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # 4. Always delete the temporary file so your server disk doesn't fill up
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
