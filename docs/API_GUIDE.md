# API Usage Guide

## Getting Started

### 1. Start the API Server

```bash
# From project root
python -m uvicorn src.api.main:app --reload

# Custom host and port
python -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000
```

### 2. Access Interactive Documentation

Once the server is running:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## API Endpoints

### 1. Health Check

**GET** `/health`

Check if the API is operational.

**Response**:
```json
{
  "status": "healthy",
  "services": {
    "classifier": "operational",
    "trimmer": "operational",
    "extractor": "operational"
  }
}
```

**cURL**:
```bash
curl http://localhost:8000/health
```

---

### 2. Classify Document

**POST** `/classify`

Classify document type and return confidence score.

**Parameters**:
- `file`: PDF file (multipart/form-data)

**Response**:
```json
{
  "file_path": "/path/to/document.pdf",
  "document_type": "form16",
  "confidence": 0.85,
  "method": "keyword_matching",
  "preview": "FORM 16 Certificate under section..."
}
```

**cURL**:
```bash
curl -X POST "http://localhost:8000/classify" \
  -H "accept: application/json" \
  -F "file=@form16.pdf"
```

**Python**:
```python
import requests

with open('form16.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/classify',
        files={'file': f}
    )
    print(response.json())
```

---

### 3. Trim Document

**POST** `/trim`

Remove instruction pages and return trimmed PDF.

**Parameters**:
- `file`: PDF file (multipart/form-data)

**Response**:
- Trimmed PDF file (download)

**cURL**:
```bash
curl -X POST "http://localhost:8000/trim" \
  -F "file=@document.pdf" \
  -o trimmed_output.pdf
```

**Python**:
```python
import requests

with open('document.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/trim',
        files={'file': f}
    )

    # Save trimmed PDF
    with open('trimmed_output.pdf', 'wb') as out:
        out.write(response.content)
```

---

### 4. Preview Trimming

**POST** `/trim/preview`

Preview which pages would be removed without actually trimming.

**Parameters**:
- `file`: PDF file (multipart/form-data)

**Response**:
```json
{
  "total_pages": 5,
  "instruction_pages": [
    {
      "page_number": 1,
      "is_instruction_page": true,
      "instruction_keyword_count": 3,
      "instruction_keywords_found": ["instruction", "how to fill", "guidelines"]
    }
  ],
  "content_pages": [...],
  "pages_to_remove": [1],
  "pages_to_keep": [2, 3, 4, 5]
}
```

**cURL**:
```bash
curl -X POST "http://localhost:8000/trim/preview" \
  -F "file=@document.pdf"
```

---

### 5. Extract Data

**POST** `/extract`

Extract structured data from document.

**Parameters**:
- `file`: PDF file (multipart/form-data)
- `doc_type`: Document type (optional) - form16, invoice, etc.
- `use_llm`: Boolean, use OpenAI GPT (default: false)
- `api_key`: OpenAI API key (required if use_llm=true)

**Response**:
```json
{
  "document_type": "form16",
  "extraction_method": "regex_patterns",
  "employee_name": "John Doe",
  "pan": "ABCDE1234F",
  "tan": "WXYZ5678P",
  "financial_year": "2023-24",
  "gross_salary": 500000.0,
  "total_income": 450000.0,
  "tax_deducted": 45000.0
}
```

**cURL**:
```bash
# Basic extraction
curl -X POST "http://localhost:8000/extract" \
  -F "file=@form16.pdf" \
  -F "doc_type=form16"

# With LLM
curl -X POST "http://localhost:8000/extract" \
  -F "file=@form16.pdf" \
  -F "use_llm=true" \
  -F "api_key=sk-..."
```

**Python**:
```python
import requests

# Basic extraction
with open('form16.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/extract',
        files={'file': f},
        data={'doc_type': 'form16'}
    )
    data = response.json()
    print(f"Employee: {data.get('employee_name')}")
    print(f"Income: {data.get('total_income')}")

# With OpenAI
with open('complex_doc.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/extract',
        files={'file': f},
        data={
            'use_llm': True,
            'api_key': 'sk-your-api-key'
        }
    )
    print(response.json())
```

---

### 6. Complete Pipeline

**POST** `/process`

Run complete document processing pipeline.

**Parameters**:
- `file`: PDF file (multipart/form-data)
- `perform_trimming`: Boolean (default: true)
- `extract_data`: Boolean (default: true)
- `use_llm`: Boolean (default: false)
- `api_key`: OpenAI API key (optional)

**Response**:
```json
{
  "classification": {
    "document_type": "form16",
    "confidence": 0.85,
    "method": "keyword_matching"
  },
  "trimming": {
    "pages_removed": 1,
    "pages_kept": 4,
    "instruction_pages": [1]
  },
  "extraction": {
    "employee_name": "John Doe",
    "pan": "ABCDE1234F",
    "gross_salary": 500000.0,
    ...
  }
}
```

**cURL**:
```bash
curl -X POST "http://localhost:8000/process" \
  -F "file=@document.pdf" \
  -F "perform_trimming=true" \
  -F "extract_data=true"
```

**Python**:
```python
import requests

with open('form16.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/process',
        files={'file': f},
        data={
            'perform_trimming': True,
            'extract_data': True
        }
    )

    result = response.json()
    print(f"Document Type: {result['classification']['document_type']}")
    print(f"Pages Removed: {result['trimming']['pages_removed']}")
    print(f"Extracted Fields: {len(result['extraction'])}")
```

---

### 7. Extract Tables

**POST** `/extract/tables`

Extract all tables from document.

**Parameters**:
- `file`: PDF file (multipart/form-data)

**Response**:
```json
{
  "table_count": 2,
  "tables": [
    [
      ["Header 1", "Header 2", "Header 3"],
      ["Row 1 Col 1", "Row 1 Col 2", "Row 1 Col 3"],
      ["Row 2 Col 1", "Row 2 Col 2", "Row 2 Col 3"]
    ],
    [...]
  ]
}
```

**cURL**:
```bash
curl -X POST "http://localhost:8000/extract/tables" \
  -F "file=@document.pdf"
```

---

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200 OK`: Success
- `400 Bad Request`: Invalid input
- `404 Not Found`: Endpoint not found
- `500 Internal Server Error`: Processing error

**Error Response Format**:
```json
{
  "detail": "Error message describing what went wrong"
}
```

**Example**:
```json
{
  "detail": "Classification failed: PDF file not found"
}
```

---

## Rate Limiting

Currently, there are no rate limits. For production deployment, consider:
- Adding rate limiting middleware
- Implementing authentication
- Setting up request quotas

---

## Best Practices

### 1. File Size
- Recommended: < 10 MB per file
- For larger files, consider pagination or chunking

### 2. Document Quality
- Digital PDFs work best (vs. scanned images)
- Clear text and structure improve accuracy
- For scanned documents, ensure good scan quality

### 3. Error Handling
```python
import requests

try:
    response = requests.post(
        'http://localhost:8000/classify',
        files={'file': open('doc.pdf', 'rb')},
        timeout=30
    )
    response.raise_for_status()
    data = response.json()
except requests.exceptions.Timeout:
    print("Request timed out")
except requests.exceptions.HTTPError as e:
    print(f"HTTP error: {e}")
except Exception as e:
    print(f"Error: {e}")
```

### 4. Async Processing (for multiple files)
```python
import asyncio
import aiohttp

async def process_file(session, filepath):
    async with aiohttp.ClientSession() as session:
        with open(filepath, 'rb') as f:
            data = aiohttp.FormData()
            data.add_field('file', f)

            async with session.post(
                'http://localhost:8000/classify',
                data=data
            ) as response:
                return await response.json()

async def process_multiple_files(filepaths):
    async with aiohttp.ClientSession() as session:
        tasks = [process_file(session, fp) for fp in filepaths]
        return await asyncio.gather(*tasks)

# Usage
files = ['file1.pdf', 'file2.pdf', 'file3.pdf']
results = asyncio.run(process_multiple_files(files))
```

---

## Testing

### Using httpie
```bash
# Install httpie
pip install httpie

# Test endpoints
http GET http://localhost:8000/health
http --form POST http://localhost:8000/classify file@form16.pdf
```

### Using Postman
1. Import OpenAPI spec from http://localhost:8000/openapi.json
2. Test endpoints interactively
3. Generate code snippets in various languages

---

## Deployment

### Docker
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY src/ ./src/
EXPOSE 8000

CMD ["uvicorn", "src.api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
docker build -t doc-processing-api .
docker run -p 8000:8000 doc-processing-api
```

---

**Document Version**: 1.0
**Last Updated**: November 2024
**Author**: Obi Obiesie William
