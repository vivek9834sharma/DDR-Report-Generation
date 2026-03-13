"""
Document processing module for extracting text and structure from various document formats
"""

import logging
from pathlib import Path
from typing import List, Dict, Any
import PyPDF2
from docx import Document
import pytesseract
from pdf2image import convert_from_path
import re
import os

logger = logging.getLogger(__name__)

class DocumentProcessor:  # Make sure this is exactly "DocumentProcessor" with capital D and P
    """
    Handles extraction of text and structure from various document formats
    """
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx', '.txt', '.jpg', '.png']
    
    def extract_text(self, file_path: str) -> str:
        """
        Extract text from document based on file type
        
        Args:
            file_path: Path to the document
            
        Returns:
            Extracted text as string
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return ""
            
        suffix = file_path.suffix.lower()
        
        try:
            if suffix == '.pdf':
                return self._extract_from_pdf(file_path)
            elif suffix == '.docx':
                return self._extract_from_docx(file_path)
            elif suffix in ['.jpg', '.jpeg', '.png']:
                return self._extract_from_image(file_path)
            elif suffix == '.txt':
                return self._extract_from_txt(file_path)
            else:
                logger.warning(f"Unsupported file format: {suffix}")
                return self._extract_from_txt(file_path)  # Try as text
        except Exception as e:
            logger.error(f"Error extracting from {file_path}: {str(e)}")
            return ""
    
    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            if not text.strip():  # If no text extracted, try OCR
                text = self._ocr_pdf(file_path)
                
        except Exception as e:
            logger.error(f"Error extracting from PDF: {str(e)}")
            text = self._ocr_pdf(file_path)
        
        return self._clean_text(text)
    
    def _extract_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return self._clean_text(text)
        except Exception as e:
            logger.error(f"Error extracting from DOCX: {str(e)}")
            return ""
    
    def _extract_from_image(self, file_path: Path) -> str:
        """Extract text from image using OCR"""
        try:
            text = pytesseract.image_to_string(str(file_path))
            return self._clean_text(text)
        except Exception as e:
            logger.error(f"Error extracting from image: {str(e)}")
            return ""
    
    def _extract_from_txt(self, file_path: Path) -> str:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try different encoding
            with open(file_path, 'r', encoding='latin-1') as file:
                return file.read()
    
    def _ocr_pdf(self, file_path: Path) -> str:
        """Convert PDF to images and perform OCR"""
        text = ""
        try:
            images = convert_from_path(file_path)
            for i, image in enumerate(images):
                logger.info(f"Performing OCR on page {i+1}")
                text += pytesseract.image_to_string(image) + "\n"
        except Exception as e:
            logger.error(f"Error in PDF OCR: {str(e)}")
        return text
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        if not text:
            return ""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,;:!?()-]', '', text)
        return text.strip()