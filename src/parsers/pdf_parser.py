"""
PDF parser with OCR support
"""
import pdfplumber
import PyPDF2
from typing import Dict, List, Optional
from pathlib import Path
import json


class PDFParser:
    """Parser for PDF documents"""
    
    def __init__(self):
        """Initialize PDF parser"""
        pass
    
    def parse_pdf(self, pdf_path: str, use_ocr: bool = False) -> Dict:
        """
        Parse a PDF document (Parquet-compatible output)
        
        Args:
            pdf_path: Path to PDF file
            use_ocr: Use OCR for scanned PDFs
            
        Returns:
            Dictionary containing parsed PDF data (flattened for Parquet)
        """
        try:
            pages_data = []
            tables_data = []
            metadata_dict = {}
            full_text = ""
            
            # Extract text using pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                # Get metadata
                if pdf.metadata:
                    metadata_dict = {
                        k: str(v) if v else None 
                        for k, v in pdf.metadata.items()
                    }
                
                # Extract text and tables from each page
                for page_num, page in enumerate(pdf.pages):
                    page_text = page.extract_text()
                    
                    page_data = {
                        "page_number": page_num + 1,
                        "text": page_text or "",
                        "width": page.width,
                        "height": page.height
                    }
                    pages_data.append(page_data)
                    
                    # Extract tables
                    tables = page.extract_tables()
                    if tables:
                        for table_num, table in enumerate(tables):
                            tables_data.append({
                                "page": page_num + 1,
                                "table_num": table_num + 1,
                                "data": table,
                                "headers": table[0] if table else []
                            })
                    
                    full_text += page_text or ""
            
            # OCR fallback for scanned PDFs
            if use_ocr and not full_text.strip():
                full_text = self._ocr_pdf(pdf_path)
            
            # Return flattened structure for Parquet compatibility
            data = {
                "id": f"pdf-{Path(pdf_path).stem}",
                "source": "pdf",
                "file_path": pdf_path,
                "text": full_text,
                "num_pages": len(pages_data),
                "metadata_json": json.dumps(metadata_dict),
                "pages_json": json.dumps(pages_data),
                "tables_json": json.dumps(tables_data),
                "has_tables": len(tables_data) > 0
            }
            
            return data
            
        except Exception as e:
            raise Exception(f"Error parsing PDF {pdf_path}: {str(e)}")
    
    def _ocr_pdf(self, pdf_path: str) -> str:
        """
        Perform OCR on a scanned PDF
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        try:
            from pdf2image import convert_from_path
            import pytesseract
            
            images = convert_from_path(pdf_path)
            text = ""
            
            for image in images:
                text += pytesseract.image_to_string(image) + "\n"
            
            return text
            
        except Exception as e:
            print(f"OCR failed: {e}")
            return ""
    
    def extract_structured_data(self, pdf_path: str) -> Dict:
        """
        Extract structured data from academic papers or documents (Parquet-compatible)
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Structured data dictionary (flattened for Parquet)
        """
        data = self.parse_pdf(pdf_path)
        
        # Try to extract title (first significant text)
        lines = data["text"].split('\n')
        title = ""
        for line in lines:
            if len(line.strip()) > 10:
                title = line.strip()
                break
        
        # Extract sections (simple heuristic)
        sections = []
        current_section = None
        
        for line in lines:
            line = line.strip()
            # Detect section headers (all caps or numbered)
            if line.isupper() and len(line) > 3:
                if current_section:
                    sections.append(current_section)
                current_section = {"title": line, "content": ""}
            elif current_section:
                current_section["content"] += line + " "
        
        if current_section:
            sections.append(current_section)
        
        # Return flattened structure
        return {
            "id": data["id"],
            "source": data["source"],
            "file_path": data["file_path"],
            "title": title,
            "full_text": data["text"],
            "num_pages": data["num_pages"],
            "sections_json": json.dumps(sections),
            "tables_json": data["tables_json"],
            "metadata_json": data["metadata_json"],
            "has_tables": data["has_tables"]
        }
