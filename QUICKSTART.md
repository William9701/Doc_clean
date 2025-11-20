# Quick Start Guide

Get up and running in 5 minutes!

## Installation

### 1. Clone or Download
```bash
cd Doc_clean
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

**Note**: Some dependencies might take a few minutes to install (PyMuPDF, transformers, etc.)

---

## Testing the System

### Option 1: Run Demo (No PDF Required)
```bash
python demo.py
```

This will show you:
- How classification works
- How trimming works
- How extraction works
- API usage examples

### Option 2: Run API Server
```bash
python -m uvicorn src.api.main:app --reload
```

Then visit:
- **Interactive Docs**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/health

### Option 3: Use Python Code Directly

Create a test script:

```python
# test.py
from src.classification import DocumentClassifier
from src.trimming import DocumentTrimmer
from src.extraction import TextExtractor

# Initialize
classifier = DocumentClassifier()
trimmer = DocumentTrimmer()
extractor = TextExtractor()

# Test with your Form 16
pdf_path = "path/to/your/form16.pdf"

# Classify
result = classifier.classify(pdf_path)
print(f"Document Type: {result['document_type']}")
print(f"Confidence: {result['confidence']}")

# Trim
trimmed = trimmer.trim_document(pdf_path, "output_trimmed.pdf")
print(f"Removed {trimmed['pages_removed']} instruction pages")

# Extract
data = extractor.extract_form16_data(pdf_path)
print(f"Employee: {data.get('employee_name')}")
print(f"PAN: {data.get('pan')}")
print(f"Income: {data.get('total_income')}")
```

Run it:
```bash
python test.py
```

---

## Testing with Sample PDFs

If you have a Form 16 PDF:

### Using API:
```bash
# Start server first
python -m uvicorn src.api.main:app --reload

# In another terminal:
# Classify
curl -X POST "http://localhost:8000/classify" -F "file=@form16.pdf"

# Extract data
curl -X POST "http://localhost:8000/extract" -F "file=@form16.pdf" -F "doc_type=form16"

# Complete pipeline
curl -X POST "http://localhost:8000/process" \
  -F "file=@form16.pdf" \
  -F "perform_trimming=true" \
  -F "extract_data=true"
```

### Using Python:
```python
import requests

# Classify document
with open('form16.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/classify',
        files={'file': f}
    )
    print(response.json())

# Extract data
with open('form16.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/extract',
        files={'file': f},
        data={'doc_type': 'form16'}
    )
    print(response.json())
```

---

## Running Tests

```bash
# Run all tests
python -m unittest discover tests

# Run specific test
python -m unittest tests.test_classifier
python -m unittest tests.test_extractor
```

---

## Troubleshooting

### Issue: Import errors
**Solution**: Make sure you're running from the project root directory

### Issue: PyMuPDF installation fails
**Solution**:
```bash
pip install --upgrade pip
pip install PyMuPDF==1.23.8
```

### Issue: Missing dependencies
**Solution**:
```bash
pip install -r requirements.txt --upgrade
```

### Issue: API server won't start
**Solution**: Check if port 8000 is already in use
```bash
# Use a different port
python -m uvicorn src.api.main:app --port 8001
```

---

## Project Structure

```
Doc_clean/
├── src/                    # Source code
│   ├── classification/     # Document classifier
│   ├── trimming/          # Document trimmer
│   ├── extraction/        # Text extractor
│   └── api/               # FastAPI app
├── tests/                 # Unit tests
├── docs/                  # Documentation
├── demo.py                # Demo script
├── requirements.txt       # Dependencies
└── ASSIGNMENT_ANSWERS.md  # Assignment submission
```

---

## Next Steps

1. ✅ Read [ASSIGNMENT_ANSWERS.md](ASSIGNMENT_ANSWERS.md) for complete solution overview
2. ✅ Check [docs/RESEARCH_SOLUTIONS.md](docs/RESEARCH_SOLUTIONS.md) for technical details
3. ✅ Review [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for system design
4. ✅ See [docs/API_GUIDE.md](docs/API_GUIDE.md) for API documentation

---

## Support

For questions or issues:
- Check documentation in `docs/` folder
- Review code comments in source files
- Run demo script for examples

---

**Ready to impress Kramasoft!** 🚀
