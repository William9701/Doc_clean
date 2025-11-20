"""
Document Trimming Module
Removes instruction pages and keeps only actual form/content pages
"""

import fitz  # PyMuPDF
import pdfplumber
from typing import List, Dict, Tuple
import re
from pathlib import Path


class DocumentTrimmer:
    """
    Intelligent document trimming to remove instruction pages
    Uses multiple heuristics to identify non-essential pages
    """

    def __init__(self):
        self.instruction_keywords = [
            'instruction', 'instructions', 'how to fill', 'guidelines',
            'please note', 'important note', 'filling instructions',
            'general instructions', 'read carefully', 'before filling'
        ]

    def analyze_page(self, pdf_path: str, page_num: int) -> Dict:
        """
        Analyze a single page to determine if it's an instruction page
        Returns metrics and classification
        """
        try:
            # Use PyMuPDF for text extraction
            doc = fitz.open(pdf_path)
            page = doc[page_num]
            text = page.get_text().lower()

            # Use pdfplumber for table detection
            with pdfplumber.open(pdf_path) as pdf:
                plumber_page = pdf.pages[page_num]
                tables = plumber_page.extract_tables()

            doc.close()

            # Calculate metrics
            metrics = {
                'page_number': page_num + 1,
                'text_length': len(text),
                'has_tables': len(tables) > 0,
                'table_count': len(tables),
                'instruction_keyword_count': 0,
                'instruction_keywords_found': [],
                'text_density': self._calculate_text_density(text),
                'is_instruction_page': False
            }

            # Check for instruction keywords
            for keyword in self.instruction_keywords:
                if keyword in text:
                    metrics['instruction_keyword_count'] += 1
                    metrics['instruction_keywords_found'].append(keyword)

            # Decision logic
            metrics['is_instruction_page'] = self._is_instruction_page(metrics)

            return metrics

        except Exception as e:
            raise Exception(f"Error analyzing page {page_num}: {str(e)}")

    def _calculate_text_density(self, text: str) -> float:
        """Calculate ratio of text to whitespace"""
        if not text:
            return 0.0

        non_whitespace = len(text.replace(' ', '').replace('\n', ''))
        return non_whitespace / len(text) if len(text) > 0 else 0.0

    def _is_instruction_page(self, metrics: Dict) -> bool:
        """
        Determine if page is an instruction page based on metrics
        Heuristic rules:
        1. High instruction keyword count
        2. No tables (forms usually have tables)
        3. Text-heavy content
        """
        # Strong indicator: Multiple instruction keywords
        if metrics['instruction_keyword_count'] >= 2:
            return True

        # Medium indicator: Some keywords + no tables
        if metrics['instruction_keyword_count'] >= 1 and not metrics['has_tables']:
            return True

        # Weak indicator: Very text-heavy page with no structure
        if metrics['text_density'] > 0.6 and not metrics['has_tables'] and metrics['text_length'] > 1000:
            return True

        return False

    def analyze_document(self, pdf_path: str) -> List[Dict]:
        """Analyze all pages in document"""
        doc = fitz.open(pdf_path)
        total_pages = len(doc)
        doc.close()

        results = []
        for page_num in range(total_pages):
            page_analysis = self.analyze_page(pdf_path, page_num)
            results.append(page_analysis)

        return results

    def trim_document(self, pdf_path: str, output_path: str = None) -> Dict:
        """
        Remove instruction pages and save trimmed document
        Returns summary of trimming operation
        """
        if output_path is None:
            # Generate output path
            path = Path(pdf_path)
            output_path = str(path.parent / f"{path.stem}_trimmed{path.suffix}")

        # Analyze all pages
        page_analysis = self.analyze_document(pdf_path)

        # Identify pages to keep
        pages_to_keep = [
            p['page_number'] - 1  # Convert to 0-indexed
            for p in page_analysis
            if not p['is_instruction_page']
        ]

        # Create trimmed PDF
        doc = fitz.open(pdf_path)
        trimmed_doc = fitz.open()

        for page_num in pages_to_keep:
            trimmed_doc.insert_pdf(doc, from_page=page_num, to_page=page_num)

        trimmed_doc.save(output_path)
        trimmed_doc.close()
        doc.close()

        # Generate summary
        instruction_pages = [
            p['page_number']
            for p in page_analysis
            if p['is_instruction_page']
        ]

        summary = {
            'input_file': pdf_path,
            'output_file': output_path,
            'total_pages': len(page_analysis),
            'pages_removed': len(instruction_pages),
            'pages_kept': len(pages_to_keep),
            'instruction_pages': instruction_pages,
            'kept_pages': [p + 1 for p in pages_to_keep],  # Convert back to 1-indexed
            'page_analysis': page_analysis
        }

        return summary

    def preview_trimming(self, pdf_path: str) -> Dict:
        """
        Preview what would be trimmed without saving
        Useful for verification before actual trimming
        """
        page_analysis = self.analyze_document(pdf_path)

        instruction_pages = [
            p for p in page_analysis if p['is_instruction_page']
        ]
        content_pages = [
            p for p in page_analysis if not p['is_instruction_page']
        ]

        return {
            'total_pages': len(page_analysis),
            'instruction_pages': instruction_pages,
            'content_pages': content_pages,
            'pages_to_remove': [p['page_number'] for p in instruction_pages],
            'pages_to_keep': [p['page_number'] for p in content_pages]
        }


# Example usage
if __name__ == "__main__":
    trimmer = DocumentTrimmer()

    # Preview trimming
    # preview = trimmer.preview_trimming("sample_document.pdf")
    # print("Preview:", preview)

    # Perform trimming
    # result = trimmer.trim_document("sample_document.pdf")
    # print("Trimmed:", result)
