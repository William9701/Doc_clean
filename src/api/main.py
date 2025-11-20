"""
FastAPI Application for Document Processing
Provides REST API endpoints for classification, trimming, and extraction
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import os
import tempfile
import shutil
from pathlib import Path
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from classification import DocumentClassifier
from trimming import DocumentTrimmer
from extraction import TextExtractor


app = FastAPI(
    title="AI Document Processing API",
    description="Classify, trim, and extract data from documents",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize processors
classifier = DocumentClassifier()
trimmer = DocumentTrimmer()
extractor = TextExtractor()

# Temp directory for file operations
TEMP_DIR = Path(tempfile.gettempdir()) / "doc_processing"
TEMP_DIR.mkdir(exist_ok=True)


# Response Models
class ClassificationResponse(BaseModel):
    file_path: str
    document_type: str
    confidence: float
    method: str


class TrimResponse(BaseModel):
    input_file: str
    output_file: str
    total_pages: int
    pages_removed: int
    pages_kept: int
    instruction_pages: list
    kept_pages: list


class ExtractionResponse(BaseModel):
    document_type: str
    extraction_method: str
    data: Dict[str, Any]


@app.get("/")
async def root():
    """API root endpoint"""
    return {
        "message": "AI Document Processing API",
        "version": "1.0.0",
        "endpoints": {
            "classify": "/classify",
            "trim": "/trim",
            "extract": "/extract",
            "process": "/process",
            "health": "/health"
        },
        "author": "Obi Obiesie William"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "services": {
            "classifier": "operational",
            "trimmer": "operational",
            "extractor": "operational"
        }
    }


@app.post("/classify")
async def classify_document(file: UploadFile = File(...)):
    """
    Classify document type

    - **file**: PDF file to classify

    Returns document type and confidence score
    """
    try:
        # Save uploaded file
        temp_path = TEMP_DIR / file.filename
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Classify
        result = classifier.classify(str(temp_path))

        # Cleanup
        os.remove(temp_path)

        return JSONResponse(content=result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Classification failed: {str(e)}")


@app.post("/trim")
async def trim_document(file: UploadFile = File(...)):
    """
    Remove instruction pages from document

    - **file**: PDF file to trim

    Returns trimmed PDF file
    """
    try:
        # Save uploaded file
        input_path = TEMP_DIR / file.filename
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Generate output path
        output_path = TEMP_DIR / f"{Path(file.filename).stem}_trimmed.pdf"

        # Trim
        result = trimmer.trim_document(str(input_path), str(output_path))

        # Cleanup input
        os.remove(input_path)

        # Return trimmed file
        return FileResponse(
            path=output_path,
            filename=f"{Path(file.filename).stem}_trimmed.pdf",
            media_type="application/pdf"
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Trimming failed: {str(e)}")


@app.post("/trim/preview")
async def preview_trim(file: UploadFile = File(...)):
    """
    Preview trimming without saving

    - **file**: PDF file to analyze

    Returns information about which pages would be removed
    """
    try:
        # Save uploaded file
        temp_path = TEMP_DIR / file.filename
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Preview
        result = trimmer.preview_trimming(str(temp_path))

        # Cleanup
        os.remove(temp_path)

        return JSONResponse(content=result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Preview failed: {str(e)}")


@app.post("/extract")
async def extract_data(
    file: UploadFile = File(...),
    doc_type: Optional[str] = Form(None),
    use_llm: bool = Form(False),
    api_key: Optional[str] = Form(None)
):
    """
    Extract structured data from document

    - **file**: PDF file to extract from
    - **doc_type**: Optional document type (form16, invoice, etc.)
    - **use_llm**: Use OpenAI GPT for extraction (requires api_key)
    - **api_key**: OpenAI API key (optional)

    Returns extracted structured data
    """
    try:
        # Save uploaded file
        temp_path = TEMP_DIR / file.filename
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract
        if use_llm and api_key:
            result = extractor.extract_with_llm(str(temp_path), api_key)
        else:
            result = extractor.extract_auto(str(temp_path), doc_type)

        # Cleanup
        os.remove(temp_path)

        return JSONResponse(content=result)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")


@app.post("/process")
async def process_document(
    file: UploadFile = File(...),
    perform_trimming: bool = Form(True),
    extract_data: bool = Form(True),
    use_llm: bool = Form(False),
    api_key: Optional[str] = Form(None)
):
    """
    Complete document processing pipeline

    1. Classify document
    2. Trim instruction pages (optional)
    3. Extract structured data (optional)

    - **file**: PDF file to process
    - **perform_trimming**: Whether to trim document
    - **extract_data**: Whether to extract data
    - **use_llm**: Use OpenAI GPT for extraction
    - **api_key**: OpenAI API key (optional)

    Returns complete processing results
    """
    try:
        # Save uploaded file
        input_path = TEMP_DIR / file.filename
        with open(input_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        results = {}

        # Step 1: Classify
        classification = classifier.classify(str(input_path))
        results['classification'] = classification

        current_path = str(input_path)

        # Step 2: Trim (optional)
        if perform_trimming:
            output_path = TEMP_DIR / f"{Path(file.filename).stem}_trimmed.pdf"
            trim_result = trimmer.trim_document(current_path, str(output_path))
            results['trimming'] = {
                'pages_removed': trim_result['pages_removed'],
                'pages_kept': trim_result['pages_kept'],
                'instruction_pages': trim_result['instruction_pages']
            }
            current_path = str(output_path)

        # Step 3: Extract (optional)
        if extract_data:
            doc_type = classification.get('document_type')
            if use_llm and api_key:
                extraction = extractor.extract_with_llm(current_path, api_key)
            else:
                extraction = extractor.extract_auto(current_path, doc_type)
            results['extraction'] = extraction

        # Cleanup
        os.remove(input_path)
        if perform_trimming and os.path.exists(output_path):
            os.remove(output_path)

        return JSONResponse(content=results)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@app.post("/extract/tables")
async def extract_tables(file: UploadFile = File(...)):
    """
    Extract all tables from document

    - **file**: PDF file

    Returns all tables found in the document
    """
    try:
        # Save uploaded file
        temp_path = TEMP_DIR / file.filename
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Extract tables
        tables = extractor.extract_tables(str(temp_path))

        # Cleanup
        os.remove(temp_path)

        return JSONResponse(content={
            "table_count": len(tables),
            "tables": tables
        })

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Table extraction failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
