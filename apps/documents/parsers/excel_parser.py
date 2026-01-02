from openpyxl import load_workbook
from typing import Dict, Any
import logging

logger = logging.getLogger(__name__)

class ExcelParser:
    """Parser for Excel files"""
    
    @staticmethod
    def extract_text(file_path: str, max_rows: int = 1000) -> str:
        """Extract text from Excel file"""
        text_parts = []
        try:
            workbook = load_workbook(filename=file_path, read_only=True, data_only=True)
            
            for sheet_name in workbook.sheetnames:
                worksheet = workbook[sheet_name]
                text_parts.append(f"=== Sheet: {sheet_name} ===")
                
                row_count = 0
                for row in worksheet.iter_rows(values_only=True):
                    if row_count >= max_rows:
                        text_parts.append(f"... (showing first {max_rows} rows)")
                        break
                    
                    row_text = " | ".join([str(cell) for cell in row if cell is not None])
                    if row_text.strip():
                        text_parts.append(row_text)
                        row_count += 1
            
            text = "\n".join(text_parts)
            logger.info(f"Extracted {len(text)} characters from Excel")
            
        except Exception as e:
            logger.error(f"Error extracting text from Excel: {str(e)}")
            raise
        
        return text.strip()
    
    @staticmethod
    def extract_structured_data(file_path: str) -> Dict[str, Any]:
        """Extract structured data from Excel"""
        data = {'sheets': {}, 'summary': {}}
        
        try:
            workbook = load_workbook(filename=file_path, read_only=True, data_only=True)
            
            for sheet_name in workbook.sheetnames[:10]:
                worksheet = workbook[sheet_name]
                
                max_row = worksheet.max_row
                max_column = worksheet.max_column
                
                # Extract header row
                headers = []
                if max_row > 0 and max_column > 0:
                    header_row = next(worksheet.iter_rows(min_row=1, max_row=1, values_only=True))
                    headers = [str(cell) if cell is not None else f"Column_{i+1}" 
                              for i, cell in enumerate(header_row)]
                
                # Extract sample data
                sample_data = []
                for i, row in enumerate(worksheet.iter_rows(min_row=2, max_row=min(6, max_row), values_only=True)):
                    row_data = {}
                    for j, cell in enumerate(row):
                        if j < len(headers):
                            row_data[headers[j]] = cell
                        else:
                            row_data[f"Column_{j+1}"] = cell
                    sample_data.append(row_data)
                
                data['sheets'][sheet_name] = {
                    'dimensions': {'rows': max_row, 'columns': max_column},
                    'headers': headers,
                    'sample_data': sample_data
                }
            
            data['summary'] = {
                'sheet_count': len(workbook.sheetnames),
                'total_sheets_processed': len(data['sheets']),
            }
            
        except Exception as e:
            logger.error(f"Error extracting structured data from Excel: {str(e)}")
        
        return data