
import os
import shutil
import tempfile

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from summarizer import summarize_pdf

app = FastAPI(title="AI Document Summarizer API")


# ==========================================
# FRONTEND: HTML + CSS + JAVASCRIPT
# ==========================================

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>DocuMind | AI Document Summarizer</title>

    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>

    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">

    <style>

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Inter', sans-serif;
            background: #f8f9fc;
            color: #172033;
            min-height: 100vh;
        }

        .navbar {
            height: 76px;
            padding: 0 9%;
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: white;
            border-bottom: 1px solid #e9ebf1;
        }

        .brand {
            display: flex;
            align-items: center;
            gap: 12px;
            font-size: 20px;
            font-weight: 800;
        }

        .brand-icon {
            width: 38px;
            height: 38px;
            background: #4f46e5;
            color: white;
            border-radius: 11px;
            display: grid;
            place-items: center;
        }

        .nav-label {
            font-size: 10px;
            letter-spacing: 1.5px;
            color: #858da0;
            font-weight: 700;
        }

        .container {
            max-width: 850px;
            margin: auto;
            padding: 85px 24px 70px;
        }

        .hero {
            text-align: center;
            margin-bottom: 50px;
        }

        .eyebrow {
            color: #4f46e5;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.3px;
            margin-bottom: 25px;
        }

        .hero h1 {
            font-size: clamp(38px, 6vw, 58px);
            line-height: 1.13;
            letter-spacing: -2.5px;
        }

        .hero h1 span {
            color: #4f46e5;
        }

        .hero p {
            max-width: 540px;
            margin: 20px auto 0;
            color: #737d91;
            line-height: 1.8;
            font-size: 15px;
        }

        .workspace {
            background: white;
            border: 1px solid #e9ebf1;
            border-radius: 18px;
            padding: 32px;
            box-shadow: 0 12px 40px rgba(30, 41, 59, 0.04);
        }

        .section-heading {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 24px;
        }

        .section-heading h2 {
            font-size: 18px;
            margin-bottom: 6px;
        }

        .section-heading p {
            font-size: 13px;
            color: #8991a2;
        }

        .file-type {
            font-size: 10px;
            background: #eef0ff;
            color: #4f46e5;
            padding: 7px 10px;
            border-radius: 6px;
            font-weight: 700;
        }

        .upload-area {
            border: 2px dashed #d9dcef;
            background: #fafaff;
            border-radius: 14px;
            min-height: 235px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            transition: 0.2s;
            padding: 25px;
            text-align: center;
        }

        .upload-area:hover,
        .upload-area.dragging {
            border-color: #6366f1;
            background: #f4f4ff;
        }

        .upload-icon {
            width: 54px;
            height: 54px;
            border-radius: 15px;
            background: #eeefff;
            color: #4f46e5;
            display: grid;
            place-items: center;
            font-size: 30px;
            margin-bottom: 17px;
        }

        .upload-area h3 {
            font-size: 15px;
            margin-bottom: 8px;
        }

        .upload-area p {
            color: #7e8799;
            font-size: 13px;
        }

        .upload-note {
            font-size: 11px;
            color: #a0a6b4;
            margin-top: 20px;
        }

        .file-card {
            display: flex;
            align-items: center;
            gap: 14px;
            border: 1px solid #e9ebf1;
            padding: 14px;
            border-radius: 10px;
            margin-top: 18px;
        }

        .pdf-icon {
            background: #fff0f0;
            color: #e34b4b;
            padding: 12px;
            border-radius: 8px;
            font-size: 11px;
            font-weight: 800;
        }

        .file-info {
            flex: 1;
            min-width: 0;
            display: flex;
            flex-direction: column;
            gap: 5px;
        }

        .file-info strong {
            font-size: 13px;
            overflow-wrap: anywhere;
        }

        .file-info span {
            font-size: 11px;
            color: #9299a8;
        }

        .remove-btn {
            border: none;
            background: transparent;
            color: #e34b4b;
            font-size: 12px;
            cursor: pointer;
        }

        .summarize-btn {
            width: 100%;
            border: none;
            background: #4f46e5;
            color: white;
            border-radius: 10px;
            padding: 17px;
            font-weight: 700;
            font-size: 14px;
            margin-top: 22px;
            cursor: pointer;
            transition: 0.2s;
        }

        .summarize-btn:hover:not(:disabled) {
            background: #4338ca;
        }

        .summarize-btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
        }

        .spinner {
            display: inline-block;
            width: 15px;
            height: 15px;
            border: 2px solid #ffffff70;
            border-top-color: white;
            border-radius: 50%;
            animation: spin 0.8s linear infinite;
            margin-right: 9px;
            vertical-align: middle;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }

        .error-message {
            color: #dc2626;
            background: #fef2f2;
            padding: 12px;
            border-radius: 8px;
            margin-top: 15px;
            font-size: 13px;
        }

        .privacy-note {
            text-align: center;
            font-size: 11px;
            color: #a0a6b4;
            margin-top: 15px;
        }

        .result-section {
            margin-top: 35px;
        }

        .result-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            margin-bottom: 18px;
        }

        .result-label {
            font-size: 10px;
            letter-spacing: 1.5px;
            color: #4f46e5;
            font-weight: 700;
        }

        .result-header h2 {
            margin-top: 7px;
            font-size: 21px;
        }

        .copy-btn, .reset-btn {
            border: 1px solid #e1e4ed;
            background: white;
            padding: 10px 14px;
            border-radius: 8px;
            font-size: 12px;
            cursor: pointer;
        }

        .summary-content {
            background: white;
            border: 1px solid #e9ebf1;
            border-radius: 14px;
            padding: 25px;
        }

        .summary-file {
            padding-bottom: 15px;
            border-bottom: 1px solid #e9ebf1;
            font-size: 12px;
            color: #737d91;
            overflow-wrap: anywhere;
        }

        .summary-text {
            margin-top: 22px;
            font-size: 14px;
            line-height: 1.9;
            color: #374151;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }

        .reset-btn {
            margin-top: 18px;
            color: #4f46e5;
        }

        footer {
            text-align: center;
            padding: 25px;
            font-size: 11px;
            color: #a0a6b4;
        }

        [hidden] {
            display: none !important;
        }

        @media(max-width: 600px) {
            .navbar {
                padding: 0 20px;
            }

            .nav-label {
                display: none;
            }

            .container {
                padding: 55px 16px;
            }

            .workspace {
                padding: 22px 16px;
            }

            .hero h1 {
                letter-spacing: -1.5px;
            }

            .result-header {
                align-items: flex-start;
                flex-direction: column;
            }
        }

    </style>
</head>

<body>

    <header class="navbar">
        <div class="brand">
            <div class="brand-icon">D</div>
            <span>DocuMind</span>
        </div>

        <span class="nav-label">
            AI DOCUMENT INTELLIGENCE
        </span>
    </header>

    <main class="container">

        <section class="hero">

            <div class="eyebrow">
                ● AI-POWERED DOCUMENT SUMMARIZER
            </div>

            <h1>
                Read less.<br>
                <span>Understand more.</span>
            </h1>

            <p>
                Turn lengthy PDF documents into clear,
                concise summaries. Upload your document
                and let AI do the heavy lifting.
            </p>

        </section>

        <section class="workspace">

            <div class="section-heading">
                <div>
                    <h2>Upload document</h2>
                    <p>Choose a PDF document to get started.</p>
                </div>

                <span class="file-type">PDF ONLY</span>
            </div>

            <div class="upload-area" id="uploadArea">

                <input
                    type="file"
                    id="fileInput"
                    accept=".pdf,application/pdf"
                    hidden
                >

                <div class="upload-icon">↑</div>

                <h3>Drag and drop your PDF here</h3>

                <p>or click to browse files</p>

                <span class="upload-note">
                    Supported format: PDF
                </span>

            </div>

            <div class="file-card" id="fileCard" hidden>

                <div class="pdf-icon">PDF</div>

                <div class="file-info">
                    <strong id="fileName"></strong>
                    <span id="fileSize"></span>
                </div>

                <button class="remove-btn" id="removeBtn">
                    Remove
                </button>

            </div>

            <div class="error-message" id="errorMessage" hidden></div>

            <button class="summarize-btn" id="summarizeBtn" disabled>
                Generate summary →
            </button>

            <p class="privacy-note">
                Your document is processed by the API.
            </p>

        </section>

        <section class="result-section" id="resultSection" hidden>

            <div class="result-header">

                <div>
                    <span class="result-label">YOUR RESULTS</span>
                    <h2>Document summary</h2>
                </div>

                <button class="copy-btn" id="copyBtn">
                    Copy summary
                </button>

            </div>

            <div class="summary-content">

                <div class="summary-file" id="summaryFile"></div>

                <div class="summary-text" id="summaryText"></div>

            </div>

            <button class="reset-btn" id="resetBtn">
                Summarize another document
            </button>

        </section>

    </main>

    <footer>
        DocuMind · AI-powered document intelligence
    </footer>


    <script>

        const fileInput = document.getElementById("fileInput");
        const uploadArea = document.getElementById("uploadArea");
        const fileCard = document.getElementById("fileCard");
        const fileName = document.getElementById("fileName");
        const fileSize = document.getElementById("fileSize");
        const summarizeBtn = document.getElementById("summarizeBtn");
        const errorMessage = document.getElementById("errorMessage");
        const resultSection = document.getElementById("resultSection");
        const summaryText = document.getElementById("summaryText");

        let selectedFile = null;


        function showError(message) {
            errorMessage.textContent = message;
            errorMessage.hidden = false;
        }


        function clearError() {
            errorMessage.hidden = true;
            errorMessage.textContent = "";
        }


        function selectFile(file) {

            clearError();

            if (!file) return;

            if (!file.name.toLowerCase().endsWith(".pdf")) {
                showError("Only PDF files are supported.");
                return;
            }

            if (file.type && file.type !== "application/pdf") {
                showError("Please select a valid PDF file.");
                return;
            }

            selectedFile = file;

            fileName.textContent = file.name;

            fileSize.textContent =
                (file.size / (1024 * 1024)).toFixed(2) + " MB";

            fileCard.hidden = false;
            summarizeBtn.disabled = false;
            resultSection.hidden = true;

        }


        uploadArea.addEventListener("click", () => {
            fileInput.click();
        });


        fileInput.addEventListener("change", (event) => {
            selectFile(event.target.files[0]);
        });


        uploadArea.addEventListener("dragover", (event) => {
            event.preventDefault();
            uploadArea.classList.add("dragging");
        });


        uploadArea.addEventListener("dragleave", () => {
            uploadArea.classList.remove("dragging");
        });


        uploadArea.addEventListener("drop", (event) => {
            event.preventDefault();

            uploadArea.classList.remove("dragging");

            selectFile(event.dataTransfer.files[0]);
        });


        document.getElementById("removeBtn").addEventListener("click", () => {
            resetApp();
        });


        async function summarizeDocument() {

            if (!selectedFile) {
                showError("Please upload a PDF first.");
                return;
            }

            clearError();

            summarizeBtn.disabled = true;

            summarizeBtn.innerHTML =
                '<span class="spinner"></span> Generating summary...';

            const formData = new FormData();

            formData.append("file", selectedFile);

            try {

                const response = await fetch("/summarize", {
                    method: "POST",
                    body: formData
                });

                const data = await response.json();

                if (!response.ok) {
                    throw new Error(
                        data.detail || "Something went wrong."
                    );
                }

                summaryText.textContent = data.summary;

                document.getElementById("summaryFile").textContent =
                    "📄 " + data.filename;

                resultSection.hidden = false;

                resultSection.scrollIntoView({
                    behavior: "smooth"
                });

            } catch (error) {

                showError(error.message || "Unable to connect to server.");

            } finally {

                summarizeBtn.disabled = !selectedFile;

                summarizeBtn.innerHTML = "Generate summary →";

            }

        }


        summarizeBtn.addEventListener("click", summarizeDocument);


        document.getElementById("copyBtn").addEventListener("click", async () => {

            try {
                await navigator.clipboard.writeText(summaryText.textContent);

                document.getElementById("copyBtn").textContent = "Copied!";

                setTimeout(() => {
                    document.getElementById("copyBtn").textContent = "Copy summary";
                }, 2000);

            } catch {
                showError("Unable to copy summary.");
            }

        });


        function resetApp() {

            selectedFile = null;

            fileInput.value = "";

            fileCard.hidden = true;

            resultSection.hidden = true;

            summarizeBtn.disabled = true;

            summarizeBtn.innerHTML = "Generate summary →";

            clearError();

        }


        document.getElementById("resetBtn").addEventListener("click", resetApp);

    </script>

</body>
</html>
"""


# ==========================================
# FRONTEND ROUTE
# ==========================================

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTML_PAGE


# ==========================================
# EXISTING BACKEND API
# SUMMARIZATION LOGIC PRESERVED
# ==========================================

@app.post("/summarize")
async def summarize_document(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    temp_path = ""

    try:

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        ) as temp_file:

            shutil.copyfileobj(file.file, temp_file)

            temp_path = temp_file.name

        summary = summarize_pdf(temp_path)

        return {
            "filename": file.filename,
            "summary": summary
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
