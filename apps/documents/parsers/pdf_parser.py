import PyPDF2
import re
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)

class PDFParser:
    """Parser for PDF files"""
    
    @staticmethod
    def extract_text(file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += page.extract_text() + "\n\n"
                
                logger.info(f"Extracted {len(text)} characters from PDF")
                
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise
        
        return text.strip()
    
    @staticmethod
    def extract_metadata(file_path: str) -> Dict:
        """Extract metadata from PDF"""
        metadata = {}
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                if pdf_reader.metadata:
                    metadata = {
                        'title': pdf_reader.metadata.get('/Title', ''),
                        'author': pdf_reader.metadata.get('/Author', ''),
                        'subject': pdf_reader.metadata.get('/Subject', ''),
                        'creator': pdf_reader.metadata.get('/Creator', ''),
                        'producer': pdf_reader.metadata.get('/Producer', ''),
                    }
                
                metadata.update({
                    'page_count': len(pdf_reader.pages),
                    'is_encrypted': pdf_reader.is_encrypted,
                })
                
        except Exception as e:
            logger.error(f"Error extracting PDF metadata: {str(e)}")
        
        return metadata