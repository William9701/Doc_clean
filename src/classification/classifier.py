"""
Document Classification Module
Classifies documents into types: Form 16, Invoice, ID Card, etc.
"""

import os
import re
from typing import Dict, List, Tuple
from pathlib import Path
import fitz  # PyMuPDF
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle


class DocumentClassifier:
    """
    Multi-strategy document classifier using:
    1. Keyword-based heuristics (fast, no training needed)
    2. ML-based classification (optional, requires training)
    """

    def __init__(self):
        self.document_types = {
            'form16': ['form 16', 'form-16', 'tds certificate', 'income tax', 'part a', 'part b', 'pan:', 'tan:'],
            'invoice': ['invoice', 'bill to', 'ship to', 'invoice number', 'invoice date', 'total amount', 'gst'],
            'id_card': ['aadhar', 'aadhaar', 'pan card', 'voter id', 'driving license', 'passport'],
            'salary_slip': ['salary slip', 'payslip', 'pay slip', 'basic salary', 'gross salary', 'net salary'],
            'bank_statement': ['bank statement', 'account statement', 'opening balance', 'closing balance', 'transaction'],
            'contract': ['agreement', 'contract', 'terms and conditions', 'whereas', 'party of the first part'],
        }

        self.ml_model = None
        self.vectorizer = None

    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF using PyMuPDF"""
        try:
            doc = fitz.open(pdf_path)
            text = ""
            # Extract text from first 3 pages (usually sufficient for classification)
            for page_num in range(min(3, len(doc))):
                page = doc[page_num]
                text += page.get_text()
            doc.close()
            return text.lower()
        except Exception as e:
            raise Exception(f"Error extracting text from PDF: {str(e)}")

    def classify_by_keywords(self, text: str) -> Tuple[str, float]:
        """
        Classify document using keyword matching
        Returns: (document_type, confidence_score)
        """
        text_lower = text.lower()
        scores = {}

        for doc_type, keywords in self.document_types.items():
            score = 0
            matched_keywords = []

            for keyword in keywords:
                if keyword in text_lower:
                    score += 1
                    matched_keywords.append(keyword)

            # Calculate confidence based on keyword matches
            confidence = score / len(keywords)
            scores[doc_type] = {
                'score': score,
                'confidence': confidence,
                'matched_keywords': matched_keywords
            }

        # Get best match
        if scores:
            best_type = max(scores.items(), key=lambda x: x[1]['score'])
            if best_type[1]['score'] > 0:
                return best_type[0], best_type[1]['confidence']

        return 'unknown', 0.0

    def classify(self, pdf_path: str) -> Dict:
        """
        Main classification method
        Returns detailed classification result
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")

        # Extract text
        text = self.extract_text_from_pdf(pdf_path)

        # Classify using keywords
        doc_type, confidence = self.classify_by_keywords(text)

        result = {
            'file_path': pdf_path,
            'document_type': doc_type,
            'confidence': round(confidence, 2),
            'method': 'keyword_matching',
            'preview': text[:200] + '...' if len(text) > 200 else text
        }

        # If ML model is available, use ensemble
        if self.ml_model and self.vectorizer:
            ml_type, ml_confidence = self._classify_with_ml(text)
            result['ml_prediction'] = {
                'document_type': ml_type,
                'confidence': ml_confidence
            }

            # Ensemble: Use ML if keyword matching has low confidence
            if confidence < 0.3 and ml_confidence > 0.5:
                result['document_type'] = ml_type
                result['confidence'] = ml_confidence
                result['method'] = 'ml_model'

        return result

    def _classify_with_ml(self, text: str) -> Tuple[str, float]:
        """Classify using trained ML model"""
        if not self.ml_model or not self.vectorizer:
            return 'unknown', 0.0

        try:
            X = self.vectorizer.transform([text])
            prediction = self.ml_model.predict(X)[0]
            probabilities = self.ml_model.predict_proba(X)[0]
            confidence = max(probabilities)
            return prediction, confidence
        except Exception as e:
            print(f"ML classification error: {e}")
            return 'unknown', 0.0

    def train_ml_model(self, training_data: List[Tuple[str, str]]):
        """
        Train ML classifier with labeled data
        training_data: List of (text, label) tuples
        """
        if len(training_data) < 10:
            raise ValueError("Need at least 10 training samples")

        texts, labels = zip(*training_data)

        # TF-IDF vectorization
        self.vectorizer = TfidfVectorizer(max_features=1000, ngram_range=(1, 2))
        X = self.vectorizer.fit_transform(texts)

        # Train Naive Bayes classifier
        self.ml_model = MultinomialNB()
        self.ml_model.fit(X, labels)

        print(f"ML model trained on {len(training_data)} samples")

    def save_model(self, model_path: str):
        """Save trained ML model"""
        if not self.ml_model or not self.vectorizer:
            raise ValueError("No model to save. Train the model first.")

        with open(model_path, 'wb') as f:
            pickle.dump({
                'model': self.ml_model,
                'vectorizer': self.vectorizer
            }, f)
        print(f"Model saved to {model_path}")

    def load_model(self, model_path: str):
        """Load pre-trained ML model"""
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found: {model_path}")

        with open(model_path, 'rb') as f:
            data = pickle.load(f)
            self.ml_model = data['model']
            self.vectorizer = data['vectorizer']
        print(f"Model loaded from {model_path}")


# Example usage
if __name__ == "__main__":
    classifier = DocumentClassifier()

    # Test classification (you'll need a sample PDF)
    # result = classifier.classify("sample_form16.pdf")
    # print(result)
