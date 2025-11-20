"""
Text Extraction Module
Extracts structured data from documents (employee name, income, etc.)
"""

import re
import fitz  # PyMuPDF
import pdfplumber
from typing import Dict, List, Optional, Any
from pathlib import Path
import json


class TextExtractor:
    """
    Multi-strategy text extractor for structured documents
    Supports Form 16, invoices, and other structured documents
    """

    def __init__(self):
        # Form 16 specific patterns
        self.form16_patterns = {
            'employee_name': [
                r"(?:Name of Employee|Employee Name|Name)\s*:?\s*([A-Z][a-z]+(?: [A-Z][a-z]+)*)",
                r"Name\s*:\s*([A-Z\s]+)",
            ],
            'pan': [
                r"PAN\s*(?:of Employee)?:?\s*([A-Z]{5}[0-9]{4}[A-Z]{1})",
            ],
            'tan': [
                r"TAN\s*:?\s*([A-Z]{4}[0-9]{5}[A-Z]{1})",
            ],
            'financial_year': [
                r"(?:Financial Year|F\.Y\.|FY)\s*:?\s*(\d{4}-\d{2,4})",
            ],
            'assessment_year': [
                r"(?:Assessment Year|A\.Y\.|AY)\s*:?\s*(\d{4}-\d{2,4})",
            ],
            'gross_salary': [
                r"Gross Salary\s*:?\s*₹?\s*([\d,]+(?:\.\d{2})?)",
                r"Total Gross Salary\s*:?\s*₹?\s*([\d,]+(?:\.\d{2})?)",
            ],
            'total_income': [
                r"Total (?:Taxable )?Income\s*:?\s*₹?\s*([\d,]+(?:\.\d{2})?)",
                r"Income chargeable under.*?₹?\s*([\d,]+(?:\.\d{2})?)",
            ],
            'tax_deducted': [
                r"(?:Tax Deducted|TDS)\s*:?\s*₹?\s*([\d,]+(?:\.\d{2})?)",
            ],
            'employer_name': [
                r"(?:Name of Employer|Employer Name)\s*:?\s*([A-Z][A-Za-z\s&.()]+)",
            ],
        }

        # Invoice patterns
        self.invoice_patterns = {
            'invoice_number': [
                r"Invoice (?:Number|No\.?|#)\s*:?\s*([A-Z0-9-]+)",
            ],
            'invoice_date': [
                r"Invoice Date\s*:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
                r"Date\s*:?\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",
            ],
            'total_amount': [
                r"Total Amount\s*:?\s*₹?\s*([\d,]+(?:\.\d{2})?)",
                r"Grand Total\s*:?\s*₹?\s*([\d,]+(?:\.\d{2})?)",
            ],
            'gst_number': [
                r"GST(?:IN)?\s*:?\s*([0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1})",
            ],
        }

    def extract_text_from_pdf(self, pdf_path: str, method: str = 'pdfplumber') -> str:
        """
        Extract raw text from PDF
        method: 'pdfplumber' (for digital PDFs) or 'pymupdf' (faster, but less accurate)
        """
        if method == 'pdfplumber':
            return self._extract_with_pdfplumber(pdf_path)
        else:
            return self._extract_with_pymupdf(pdf_path)

    def _extract_with_pdfplumber(self, pdf_path: str) -> str:
        """Extract text using pdfplumber (best for digital PDFs)"""
        try:
            text = ""
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
            return text
        except Exception as e:
            raise Exception(f"Error extracting text with pdfplumber: {str(e)}")

    def _extract_with_pymupdf(self, pdf_path: str) -> str:
        """Extract text using PyMuPDF (faster)"""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return text
        except Exception as e:
            raise Exception(f"Error extracting text with PyMuPDF: {str(e)}")

    def extract_with_patterns(self, text: str, patterns: Dict[str, List[str]]) -> Dict[str, Any]:
        """
        Extract fields using regex patterns
        Returns dictionary of extracted fields
        """
        extracted = {}

        for field_name, pattern_list in patterns.items():
            for pattern in pattern_list:
                match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
                if match:
                    value = match.group(1).strip()
                    extracted[field_name] = value
                    break  # Use first matching pattern

        return extracted

    def extract_form16_data(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract structured data from Form 16
        Returns all relevant fields
        """
        text = self.extract_text_from_pdf(pdf_path)
        extracted = self.extract_with_patterns(text, self.form16_patterns)

        # Clean and format extracted data
        if 'gross_salary' in extracted:
            extracted['gross_salary'] = self._clean_amount(extracted['gross_salary'])

        if 'total_income' in extracted:
            extracted['total_income'] = self._clean_amount(extracted['total_income'])

        if 'tax_deducted' in extracted:
            extracted['tax_deducted'] = self._clean_amount(extracted['tax_deducted'])

        # Add metadata
        extracted['document_type'] = 'form16'
        extracted['extraction_method'] = 'regex_patterns'

        return extracted

    def extract_invoice_data(self, pdf_path: str) -> Dict[str, Any]:
        """Extract structured data from Invoice"""
        text = self.extract_text_from_pdf(pdf_path)
        extracted = self.extract_with_patterns(text, self.invoice_patterns)

        # Clean amounts
        if 'total_amount' in extracted:
            extracted['total_amount'] = self._clean_amount(extracted['total_amount'])

        extracted['document_type'] = 'invoice'
        extracted['extraction_method'] = 'regex_patterns'

        return extracted

    def extract_tables(self, pdf_path: str) -> List[List[List[str]]]:
        """
        Extract all tables from PDF
        Returns list of tables (each table is a list of rows)
        """
        try:
            tables = []
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_tables = page.extract_tables()
                    if page_tables:
                        tables.extend(page_tables)
            return tables
        except Exception as e:
            raise Exception(f"Error extracting tables: {str(e)}")

    def extract_key_value_pairs(self, text: str) -> Dict[str, str]:
        """
        Extract key-value pairs from text
        Useful for forms with label: value format
        """
        kv_pattern = r"([A-Za-z\s]+)\s*:+\s*([^\n:]+)"
        matches = re.findall(kv_pattern, text)

        key_value_pairs = {}
        for key, value in matches:
            key_clean = key.strip()
            value_clean = value.strip()
            if key_clean and value_clean and len(key_clean) < 50:
                key_value_pairs[key_clean] = value_clean

        return key_value_pairs

    def extract_auto(self, pdf_path: str, doc_type: Optional[str] = None) -> Dict[str, Any]:
        """
        Automatic extraction based on document type
        If doc_type is None, attempts to detect it
        """
        # Extract raw text
        text = self.extract_text_from_pdf(pdf_path)

        # Auto-detect document type if not provided
        if doc_type is None:
            doc_type = self._detect_document_type(text)

        # Extract based on type
        if doc_type == 'form16':
            return self.extract_form16_data(pdf_path)
        elif doc_type == 'invoice':
            return self.extract_invoice_data(pdf_path)
        else:
            # Generic extraction
            return {
                'document_type': doc_type or 'unknown',
                'key_value_pairs': self.extract_key_value_pairs(text),
                'extraction_method': 'generic'
            }

    def _detect_document_type(self, text: str) -> str:
        """Simple document type detection"""
        text_lower = text.lower()

        if 'form 16' in text_lower or 'tds certificate' in text_lower:
            return 'form16'
        elif 'invoice' in text_lower and ('bill to' in text_lower or 'gst' in text_lower):
            return 'invoice'
        else:
            return 'unknown'

    def _clean_amount(self, amount_str: str) -> float:
        """Clean and convert amount string to float"""
        # Remove currency symbols and commas
        cleaned = re.sub(r'[₹,\s]', '', amount_str)
        try:
            return float(cleaned)
        except ValueError:
            return 0.0

    def extract_with_llm(self, pdf_path: str, api_key: Optional[str] = None) -> Dict[str, Any]:
        """
        Extract using OpenAI GPT (optional, requires API key)
        This is a fallback for complex documents
        """
        if not api_key:
            return {"error": "OpenAI API key required for LLM extraction"}

        try:
            from openai import OpenAI

            text = self.extract_text_from_pdf(pdf_path)

            # Truncate if too long
            if len(text) > 10000:
                text = text[:10000]

            client = OpenAI(api_key=api_key)
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "Extract structured information from the document and return as JSON."
                    },
                    {
                        "role": "user",
                        "content": f"Extract employee name, PAN, income, and other relevant fields from this Form 16:\n\n{text}"
                    }
                ],
                response_format={"type": "json_object"}
            )

            result = json.loads(response.choices[0].message.content)
            result['extraction_method'] = 'openai_gpt4'
            return result

        except Exception as e:
            return {"error": f"LLM extraction failed: {str(e)}"}


# Example usage
if __name__ == "__main__":
    extractor = TextExtractor()

    # Extract from Form 16
    # data = extractor.extract_form16_data("sample_form16.pdf")
    # print("Extracted Data:", json.dumps(data, indent=2))

    # Auto extraction
    # data = extractor.extract_auto("sample_document.pdf")
    # print(data)
