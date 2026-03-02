from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os

from rag import process_pdf, query_structured
from pydantic import BaseModel


app = FastAPI()

# Allow React frontend
app.add_middleware(
    CORSMiddleware,
    allow_methods=["*"],
    allow_headers=["*"],
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ---------------------------
# Upload PDF Endpoint
# ---------------------------
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    file_path = os.path.join(UPLOAD_DIR, file.filename)

    # Save uploaded file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Process PDF → OCR → Structured Extraction → Validation
    validated_pdf = process_pdf(file_path)

    # Build frontend-friendly response
    if validated_pdf["validation_errors"]:
        return {
            "message": "PDF processed with some validation issues",
            "validation_errors": validated_pdf["validation_errors"],
            "data": {
                k: v
                for k, v in validated_pdf.items()
                if k not in ["validation_errors", "is_valid"]
            },
            "is_valid": validated_pdf["is_valid"],
        }
    else:
        return {
            "message": "PDF processed successfully",
            "data": {
                k: v
                for k, v in validated_pdf.items()
                if k not in ["validation_errors", "is_valid"]
            },
            "is_valid": validated_pdf["is_valid"],
        }


# ---------------------------
# Query Endpoint
# ---------------------------
from rag import query_structured


class QueryRequest(BaseModel):
    question: str


@app.post("/query")
async def query_pdf(request: QueryRequest):
    print("Query endpoint called")
    answer = query_structured(request.question)
    return {"answer": answer}
