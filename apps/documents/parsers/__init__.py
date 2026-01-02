from .pdf_parser import PDFParser
from .docx_parser import DOCXParser
from .excel_parser import ExcelParser

class DocumentParser:
    """Unified parser for different document types"""
    
    @staticmethod
    def parse(file_path: str, file_type: str = None) -> dict:
        """
        Parse document based on file type
        
        Args:
            file_path: Path to document
            file_type: File type (pdf, docx, xlsx, etc.)
            
        Returns:
            Parsed content and metadata
        """
        if not file_type:
            # Infer from file extension
            import os
            file_type = os.path.splitext(file_path)[1].lower().replace('.', '')
        
        result = {
            'content': '',
            'metadata': {},
            'file_type': file_type,
            'success': False
        }
        
        try:
            if file_type in ['pdf']:
                parser = PDFParser()
                result['content'] = parser.extract_text(file_path)
                result['metadata'] = parser.extract_metadata(file_path)
                
            elif file_type in ['docx', 'doc']:
                parser = DOCXParser()
                result['content'] = parser.extract_text(file_path)
                result['metadata'] = parser.extract_structure(file_path)
                
            elif file_type in ['xlsx', 'xls']:
                parser = ExcelParser()
                result['content'] = parser.extract_text(file_path)
                result['metadata'] = parser.extract_structured_data(file_path)
                
            else:
                # Try text file
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        result['content'] = f.read()
                except UnicodeDecodeError:
                    with open(file_path, 'r', encoding='latin-1') as f:
                        result['content'] = f.read()
                
            result['success'] = True
            result['content_length'] = len(result['content'])
            
        except Exception as e:
            result['error'] = str(e)
            result['success'] = False
        
        return result