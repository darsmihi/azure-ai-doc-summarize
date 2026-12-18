import os
from dotenv import load_dotenv
from pypdf import PdfReader
from google import genai

# Load secrets from the .env file
load_dotenv()

def summarize_pdf(file_path: str) -> str:
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    reader = PdfReader(file_path)
    pdf_text = ""
    for page in reader.pages:
        pdf_text += page.extract_text() or ""

    if not pdf_text.strip():
        return "Error: No readable text found in this PDF (it might be a scanned image)."

    client = genai.Client()
    model_name = os.getenv("MODEL_NAME", "gemini-3.5-flash-lite")

    response = client.models.generate_content(
        model=model_name,
        contents=f"Summarize this document into 3 clear bullet points:\n\n{pdf_text[:10000]}"
    )
    return response.text

if __name__ == "__main__":
    summary = summarize_pdf("C:/Users/darsh/Downloads/Darshan_Nair_Resume_pc.pdf")
    print(summary)
