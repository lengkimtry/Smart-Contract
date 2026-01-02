import docx
from typing import Dict
import logging

logger = logging.getLogger(__name__)

class DOCXParser:
    """Parser for DOCX files"""
    
    @staticmethod
    def extract_text(file_path: str) -> str:
        """Extract text from DOCX file"""
        text = ""
        try:
            doc = docx.Document(file_path)
            
            # Extract paragraphs
            paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
            text = "\n".join(paragraphs)
            
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    row_text = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                    if row_text:
                        text += "\n" + " | ".join(row_text)
            
            logger.info(f"Extracted {len(text)} characters from DOCX")
            
        except Exception as e:
            logger.error(f"Error extracting text from DOCX: {str(e)}")
            raise
        
        return text.strip()
    
    @staticmethod
    def extract_structure(file_path: str) -> Dict:
        """Extract document structure"""
        structure = {'headings': [], 'paragraphs': [], 'tables': []}
        
        try:
            doc = docx.Document(file_path)
            
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    if paragraph.style.name.startswith('Heading'):
                        level = int(paragraph.style.name.replace('Heading ', '')) if paragraph.style.name != 'Heading' else 1
                        structure['headings'].append({
                            'text': paragraph.text.strip(),
                            'level': level
                        })
                    else:
                        structure['paragraphs'].append(paragraph.text.strip())
            
            structure['tables'] = [{'rows': len(t.rows), 'columns': len(t.columns)} 
                                 for t in doc.tables]
            
        except Exception as e:
            logger.error(f"Error extracting DOCX structure: {str(e)}")
        
        return structure