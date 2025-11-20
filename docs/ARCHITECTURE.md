# System Architecture

## Overview

The AI-Powered Document Processing System is built with a modular architecture consisting of three core processing modules and a REST API layer.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                        REST API Layer                        │
│                     (FastAPI Framework)                      │
└────────────┬────────────┬──────────────┬────────────────────┘
             │            │              │
    ┌────────▼────┐  ┌───▼──────┐  ┌────▼─────────┐
    │Classification│  │ Trimming │  │  Extraction  │
    │   Module     │  │  Module  │  │    Module    │
    └────────┬─────┘  └────┬─────┘  └──────┬───────┘
             │             │                │
    ┌────────▼─────────────▼────────────────▼───────┐
    │          Document Processing Layer            │
    │   (PyMuPDF, pdfplumber, scikit-learn)        │
    └───────────────────────────────────────────────┘
```

## Core Modules

### 1. Classification Module (`src/classification/`)

**Purpose**: Identify document type

**Components**:
- `DocumentClassifier` class
- Keyword-based classification
- Optional ML-based classification

**Technologies**:
- PyMuPDF (text extraction)
- scikit-learn (TF-IDF + Naive Bayes)
- Custom keyword matching

**Flow**:
```
PDF Input → Text Extraction → Keyword Matching → Classification Result
                            ↓
                      ML Model (optional)
```

**Supported Document Types**:
- Form 16
- Invoices
- ID Cards
- Salary Slips
- Bank Statements
- Contracts

---

### 2. Trimming Module (`src/trimming/`)

**Purpose**: Remove instruction pages from documents

**Components**:
- `DocumentTrimmer` class
- Page analysis engine
- Heuristic-based detection

**Technologies**:
- PyMuPDF (page manipulation)
- pdfplumber (table detection)

**Detection Heuristics**:
1. **Instruction Keyword Detection**
   - Searches for keywords like "instruction", "how to fill", "guidelines"
   - Counts keyword frequency per page

2. **Structural Analysis**
   - Detects presence of tables/forms
   - Calculates text density
   - Identifies text-heavy vs. form pages

3. **Decision Logic**:
   ```python
   if instruction_keywords >= 2:
       return INSTRUCTION_PAGE
   elif instruction_keywords >= 1 and no_tables:
       return INSTRUCTION_PAGE
   elif high_text_density and no_tables and long_text:
       return INSTRUCTION_PAGE
   else:
       return CONTENT_PAGE
   ```

**Flow**:
```
PDF Input → Page-by-Page Analysis → Classify Each Page → Remove Instruction Pages → Trimmed PDF
```

---

### 3. Extraction Module (`src/extraction/`)

**Purpose**: Extract structured data from documents

**Components**:
- `TextExtractor` class
- Regex pattern library
- Table extraction
- Optional LLM extraction

**Technologies**:
- pdfplumber (text + table extraction)
- PyMuPDF (alternative extraction)
- Regular expressions (pattern matching)
- OpenAI GPT-4 (optional, for complex cases)

**Extraction Strategies**:

1. **Pattern-Based Extraction** (Primary)
   - Predefined regex patterns for common fields
   - Fast and reliable for structured documents
   - Examples: PAN, employee name, amounts

2. **Table Extraction**
   - Uses pdfplumber's table detection
   - Preserves tabular structure
   - Returns 2D array of cells

3. **Key-Value Pair Detection**
   - Generic extraction for "Label: Value" patterns
   - Useful for unknown document formats

4. **LLM Extraction** (Fallback)
   - Uses OpenAI GPT-4 for complex documents
   - Zero-shot extraction
   - Returns structured JSON

**Flow**:
```
PDF Input → Text Extraction → Document Type Detection
                            ↓
          ┌─────────────────┴──────────────────┐
          ▼                                    ▼
    Regex Patterns                        LLM API
          ↓                                    ↓
    Structured Data ←────────────────────────┘
```

---

## REST API Layer (`src/api/`)

**Framework**: FastAPI

**Endpoints**:

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | API info |
| `/health` | GET | Health check |
| `/classify` | POST | Classify document |
| `/trim` | POST | Trim document |
| `/trim/preview` | POST | Preview trimming |
| `/extract` | POST | Extract data |
| `/process` | POST | Complete pipeline |
| `/extract/tables` | POST | Extract tables |

**Features**:
- File upload handling
- CORS support
- Automatic API documentation (Swagger)
- Error handling
- Temporary file management

---

## Data Flow

### Complete Processing Pipeline

```
1. Client uploads PDF
       ↓
2. API receives file → Save to temp directory
       ↓
3. Classification Module
   - Extract text
   - Match keywords
   - Return document type + confidence
       ↓
4. Trimming Module (optional)
   - Analyze pages
   - Identify instruction pages
   - Create trimmed PDF
       ↓
5. Extraction Module
   - Extract text from (trimmed) PDF
   - Apply patterns based on document type
   - Parse and structure data
       ↓
6. Return JSON Response
   {
     "classification": {...},
     "trimming": {...},
     "extraction": {...}
   }
       ↓
7. Cleanup temp files
```

---

## Design Principles

### 1. Modularity
- Each module is independent and can be used standalone
- Clear separation of concerns
- Easy to extend with new document types

### 2. Flexibility
- Multiple extraction strategies (regex, tables, LLM)
- Configurable parameters
- Optional processing steps

### 3. Performance
- Uses efficient libraries (PyMuPDF for speed)
- Analyzes only necessary pages
- Caching where applicable

### 4. Reliability
- Comprehensive error handling
- Fallback mechanisms
- Type hints throughout

### 5. Scalability
- Stateless API design
- Easy to containerize
- Ready for horizontal scaling

---

## Technology Stack

| Layer | Technologies |
|-------|-------------|
| **API** | FastAPI, Uvicorn, Pydantic |
| **PDF Processing** | PyMuPDF (fitz), pdfplumber |
| **Machine Learning** | scikit-learn, transformers (optional) |
| **NLP** | spaCy (optional), regex |
| **LLM** | OpenAI GPT-4 (optional) |
| **Testing** | unittest, pytest |

---

## Extension Points

### Adding New Document Types

1. **Classification**: Add keywords to `document_types` dict
2. **Extraction**: Add regex patterns to appropriate pattern dict
3. **API**: No changes needed (automatic)

### Example:
```python
# In classifier.py
self.document_types['new_type'] = [
    'keyword1', 'keyword2', 'keyword3'
]

# In extractor.py
self.new_type_patterns = {
    'field_name': [r'pattern1', r'pattern2'],
}
```

---

## Security Considerations

1. **File Validation**: Accepts only PDF files
2. **Temporary Files**: Auto-cleanup after processing
3. **API Keys**: Optional, not stored
4. **Input Sanitization**: All user inputs validated
5. **Error Messages**: Don't expose system internals

---

## Performance Characteristics

- **Classification**: < 1 second for typical PDFs
- **Trimming**: < 2 seconds for 10-page documents
- **Extraction**: < 3 seconds for complex forms
- **Complete Pipeline**: < 5 seconds end-to-end

*Benchmarks on standard hardware with digital PDFs*

---

**Document Version**: 1.0
**Last Updated**: November 2024
**Author**: Obi Obiesie William
