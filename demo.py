"""
Demo Script for Document Processing System
Demonstrates all features: classification, trimming, extraction
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from classification import DocumentClassifier
from trimming import DocumentTrimmer
from extraction import TextExtractor
import json


def demo_classification():
    """Demo document classification"""
    print("\n" + "="*60)
    print("DEMO 1: DOCUMENT CLASSIFICATION")
    print("="*60)

    classifier = DocumentClassifier()

    print("\nSupported Document Types:")
    for doc_type in classifier.document_types.keys():
        print(f"  - {doc_type}")

    print("\nClassification works by:")
    print("  1. Extracting text from PDF")
    print("  2. Matching against keyword patterns")
    print("  3. Calculating confidence score")
    print("  4. Optional ML model for enhanced accuracy")

    print("\nExample Usage:")
    print("""
    classifier = DocumentClassifier()
    result = classifier.classify("document.pdf")
    print(result)
    # Output: {
    #   'document_type': 'form16',
    #   'confidence': 0.85,
    #   'method': 'keyword_matching'
    # }
    """)


def demo_trimming():
    """Demo document trimming"""
    print("\n" + "="*60)
    print("DEMO 2: DOCUMENT TRIMMING")
    print("="*60)

    trimmer = DocumentTrimmer()

    print("\nTrimming Strategy:")
    print("  1. Analyze each page for instruction keywords")
    print("  2. Check for table/form structures")
    print("  3. Calculate text density")
    print("  4. Remove pages identified as instructions")

    print("\nInstruction Keywords Detected:")
    for keyword in trimmer.instruction_keywords[:5]:
        print(f"  - '{keyword}'")
    print(f"  - ... and {len(trimmer.instruction_keywords) - 5} more")

    print("\nExample Usage:")
    print("""
    trimmer = DocumentTrimmer()

    # Preview what would be trimmed
    preview = trimmer.preview_trimming("document.pdf")
    print(f"Will remove {len(preview['instruction_pages'])} pages")

    # Perform trimming
    result = trimmer.trim_document("document.pdf", "output_trimmed.pdf")
    print(f"Saved trimmed document with {result['pages_kept']} pages")
    """)


def demo_extraction():
    """Demo text extraction"""
    print("\n" + "="*60)
    print("DEMO 3: TEXT EXTRACTION")
    print("="*60)

    extractor = TextExtractor()

    print("\nExtraction Methods:")
    print("  1. Regex Pattern Matching (fast, reliable for structured docs)")
    print("  2. Table Extraction (for tabular data)")
    print("  3. Key-Value Pair Detection (for form fields)")
    print("  4. LLM-based Extraction (OpenAI GPT - optional)")

    print("\nForm 16 Fields Extracted:")
    for field in extractor.form16_patterns.keys():
        print(f"  - {field}")

    print("\nExample Usage:")
    print("""
    extractor = TextExtractor()

    # Auto extraction (detects document type)
    data = extractor.extract_auto("form16.pdf")

    # Specific extraction
    form16_data = extractor.extract_form16_data("form16.pdf")
    print(json.dumps(form16_data, indent=2))
    # Output: {
    #   'employee_name': 'John Doe',
    #   'pan': 'ABCDE1234F',
    #   'gross_salary': 500000.0,
    #   'total_income': 450000.0,
    #   ...
    # }

    # Table extraction
    tables = extractor.extract_tables("document.pdf")
    print(f"Found {len(tables)} tables")
    """)


def demo_complete_pipeline():
    """Demo complete processing pipeline"""
    print("\n" + "="*60)
    print("DEMO 4: COMPLETE PROCESSING PIPELINE")
    print("="*60)

    print("\nComplete Workflow:")
    print("""
    1. Upload PDF document
       ↓
    2. Classify document type
       ↓
    3. Trim instruction pages (if any)
       ↓
    4. Extract structured data
       ↓
    5. Return JSON with all results
    """)

    print("\nCode Example:")
    print("""
    from classification import DocumentClassifier
    from trimming import DocumentTrimmer
    from extraction import TextExtractor

    # Initialize
    classifier = DocumentClassifier()
    trimmer = DocumentTrimmer()
    extractor = TextExtractor()

    # Step 1: Classify
    classification = classifier.classify("document.pdf")
    print(f"Document Type: {classification['document_type']}")

    # Step 2: Trim
    trimmed = trimmer.trim_document("document.pdf", "trimmed.pdf")
    print(f"Removed {trimmed['pages_removed']} instruction pages")

    # Step 3: Extract
    data = extractor.extract_auto("trimmed.pdf")
    print(f"Extracted {len(data)} fields")

    # Complete!
    """)


def demo_api_usage():
    """Demo API endpoints"""
    print("\n" + "="*60)
    print("DEMO 5: REST API USAGE")
    print("="*60)

    print("\nStarting API Server:")
    print("  python -m uvicorn src.api.main:app --reload")
    print("\nAPI will be available at: http://localhost:8000")
    print("Interactive docs at: http://localhost:8000/docs")

    print("\nAPI Endpoints:")

    endpoints = [
        ("POST /classify", "Classify document type"),
        ("POST /trim", "Remove instruction pages"),
        ("POST /trim/preview", "Preview trimming"),
        ("POST /extract", "Extract structured data"),
        ("POST /process", "Complete pipeline"),
        ("POST /extract/tables", "Extract tables"),
    ]

    for endpoint, description in endpoints:
        print(f"  {endpoint:30} - {description}")

    print("\nCURL Examples:")
    print("""
    # Classify document
    curl -X POST "http://localhost:8000/classify" \\
      -F "file=@document.pdf"

    # Extract data
    curl -X POST "http://localhost:8000/extract" \\
      -F "file=@form16.pdf" \\
      -F "doc_type=form16"

    # Complete pipeline
    curl -X POST "http://localhost:8000/process" \\
      -F "file=@document.pdf" \\
      -F "perform_trimming=true" \\
      -F "extract_data=true"
    """)


def main():
    """Run all demos"""
    print("\n")
    print("╔════════════════════════════════════════════════════════════╗")
    print("║   AI-Powered Document Processing System - DEMO            ║")
    print("║   Author: Obi Obiesie William                             ║")
    print("╚════════════════════════════════════════════════════════════╝")

    demo_classification()
    demo_trimming()
    demo_extraction()
    demo_complete_pipeline()
    demo_api_usage()

    print("\n" + "="*60)
    print("FEATURES SUMMARY")
    print("="*60)
    print("""
✅ Document Classification
   - Form 16, Invoices, ID Cards, etc.
   - Keyword matching + Optional ML
   - Confidence scoring

✅ Document Trimming
   - Remove instruction pages automatically
   - Preview before trimming
   - Preserve form content

✅ Text Extraction
   - Regex-based field extraction
   - Table extraction
   - Key-value pair detection
   - Optional LLM extraction

✅ REST API
   - FastAPI framework
   - File upload support
   - Complete processing pipeline
   - Interactive documentation

✅ Production Ready
   - Modular architecture
   - Error handling
   - Type hints
   - Well documented
    """)

    print("\n" + "="*60)
    print("NEXT STEPS")
    print("="*60)
    print("""
1. Install dependencies:
   pip install -r requirements.txt

2. Run the API:
   python -m uvicorn src.api.main:app --reload

3. Test with sample PDFs:
   - Place your Form 16 or other documents in samples/
   - Use the API or Python code directly

4. Customize:
   - Add new document types in classifier.py
   - Add new extraction patterns in extractor.py
   - Extend API endpoints as needed
    """)

    print("\nDemo completed! 🎉\n")


if __name__ == "__main__":
    main()
