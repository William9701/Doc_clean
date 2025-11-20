"""
Unit tests for Text Extractor
"""

import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from extraction import TextExtractor


class TestTextExtractor(unittest.TestCase):
    """Test cases for TextExtractor"""

    def setUp(self):
        """Set up test fixtures"""
        self.extractor = TextExtractor()

    def test_initialization(self):
        """Test extractor initialization"""
        self.assertIsNotNone(self.extractor)
        self.assertIsNotNone(self.extractor.form16_patterns)
        self.assertIsNotNone(self.extractor.invoice_patterns)

    def test_extract_pan_pattern(self):
        """Test PAN extraction"""
        sample_text = "Employee PAN: ABCDE1234F"

        result = self.extractor.extract_with_patterns(
            sample_text,
            {'pan': self.extractor.form16_patterns['pan']}
        )

        self.assertIn('pan', result)
        self.assertEqual(result['pan'], 'ABCDE1234F')

    def test_extract_employee_name(self):
        """Test employee name extraction"""
        sample_text = "Employee Name: John Doe"

        result = self.extractor.extract_with_patterns(
            sample_text,
            {'employee_name': self.extractor.form16_patterns['employee_name']}
        )

        self.assertIn('employee_name', result)

    def test_extract_amount(self):
        """Test amount extraction"""
        sample_text = "Gross Salary: Rs. 5,00,000.00"

        result = self.extractor.extract_with_patterns(
            sample_text,
            {'gross_salary': self.extractor.form16_patterns['gross_salary']}
        )

        self.assertIn('gross_salary', result)

    def test_clean_amount(self):
        """Test amount cleaning"""
        test_cases = [
            ("5,00,000", 500000.0),
            ("₹ 1,23,456.78", 123456.78),
            ("50000", 50000.0),
        ]

        for input_amount, expected in test_cases:
            result = self.extractor._clean_amount(input_amount)
            self.assertEqual(result, expected)

    def test_key_value_extraction(self):
        """Test key-value pair extraction"""
        sample_text = """
        Name: John Doe
        Age: 30
        City: New York
        """

        result = self.extractor.extract_key_value_pairs(sample_text)

        self.assertIsInstance(result, dict)
        self.assertGreater(len(result), 0)

    def test_document_type_detection(self):
        """Test document type auto-detection"""
        form16_text = "FORM 16 TDS Certificate Part A Part B"
        invoice_text = "INVOICE Bill To Ship To GST"

        form16_type = self.extractor._detect_document_type(form16_text)
        invoice_type = self.extractor._detect_document_type(invoice_text)

        self.assertEqual(form16_type, 'form16')
        self.assertEqual(invoice_type, 'invoice')


if __name__ == '__main__':
    unittest.main()
