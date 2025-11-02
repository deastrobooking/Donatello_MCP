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
        Parse a PDF document
        
        Args:
            pdf_path: Path to PDF file
            use_ocr: Use OCR for scanned PDFs
            
        Returns:
            Dictionary containing parsed PDF data
        """
        try:
            data = {
                "id": f"pdf-{Path(pdf_path).stem}",
                "source": "pdf",
                "file_path": pdf_path,
                "pages": [],
                "metadata": {},
                "tables": [],
                "text": ""
            }
            
            # Extract text using pdfplumber
            with pdfplumber.open(pdf_path) as pdf:
                # Get metadata
                if pdf.metadata:
                    data["metadata"] = {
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
                    
                    # Extract tables
                    tables = page.extract_tables()
                    if tables:
                        for table_num, table in enumerate(tables):
                            data["tables"].append({
                                "page": page_num + 1,
                                "table_num": table_num + 1,
                                "data": table,
                                "headers": table[0] if table else []
                            })
                    
                    data["pages"].append(page_data)
                    data["text"] += page_text or ""
            
            # OCR fallback for scanned PDFs
            if use_ocr and not data["text"].strip():
                data["text"] = self._ocr_pdf(pdf_path)
            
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
        Extract structured data from academic papers or documents
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            Structured data dictionary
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
        
        return {
            "title": title,
            "full_text": data["text"],
            "sections": sections,
            "tables": data["tables"],
            "metadata": data["metadata"]
        }
