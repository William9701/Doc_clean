"""
Unit tests for Document Classifier
"""

import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from classification import DocumentClassifier


class TestDocumentClassifier(unittest.TestCase):
    """Test cases for DocumentClassifier"""

    def setUp(self):
        """Set up test fixtures"""
        self.classifier = DocumentClassifier()

    def test_initialization(self):
        """Test classifier initialization"""
        self.assertIsNotNone(self.classifier)
        self.assertIsNotNone(self.classifier.document_types)
        self.assertGreater(len(self.classifier.document_types), 0)

    def test_keyword_classification_form16(self):
        """Test keyword-based classification for Form 16"""
        sample_text = """
        FORM 16
        Certificate under section 203 of the Income-tax Act, 1961
        for tax deducted at source on salary
        Part A
        PAN: ABCDE1234F
        TAN: WXYZ5678P
        """

        doc_type, confidence = self.classifier.classify_by_keywords(sample_text)
        self.assertEqual(doc_type, 'form16')
        self.assertGreater(confidence, 0)

    def test_keyword_classification_invoice(self):
        """Test keyword-based classification for Invoice"""
        sample_text = """
        INVOICE
        Invoice Number: INV-2024-001
        Bill To: Customer Name
        GST Number: 29ABCDE1234F1Z5
        Total Amount: Rs. 50,000
        """

        doc_type, confidence = self.classifier.classify_by_keywords(sample_text)
        self.assertEqual(doc_type, 'invoice')
        self.assertGreater(confidence, 0)

    def test_keyword_classification_unknown(self):
        """Test classification with unknown document"""
        sample_text = "This is just random text with no specific pattern."

        doc_type, confidence = self.classifier.classify_by_keywords(sample_text)
        self.assertEqual(doc_type, 'unknown')
        self.assertEqual(confidence, 0.0)

    def test_document_types_coverage(self):
        """Test that all document types have keywords"""
        for doc_type, keywords in self.classifier.document_types.items():
            self.assertIsInstance(keywords, list)
            self.assertGreater(len(keywords), 0)


if __name__ == '__main__':
    unittest.main()
