"""
PDF loading utilities with scan detection and fallback mechanisms.
"""
import logging
from typing import Optional, Tuple, List
import pdfplumber
import PyPDF2
from pathlib import Path

logger = logging.getLogger(__name__)


class PDFLoader:
    """Enhanced PDF loader with scan detection and multiple extraction methods."""
    
    def __init__(self):
        self.min_chars_per_page = 50  # Threshold to detect scanned pages
        
    def load_pdf(self, file_path: str) -> Tuple[str, dict]:
        """
        Load PDF and extract text with metadata.
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Tuple of (extracted_text, metadata)
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"PDF file not found: {file_path}")
            
        metadata = {
            "file_path": str(file_path),
            "pages": 0,
            "extraction_method": None,
            "scan_detected": False,
            "warnings": []
        }
        
        # Try pdfplumber first (preferred)
        try:
            text, page_count = self._extract_with_pdfplumber(file_path)
            metadata["pages"] = page_count
            metadata["extraction_method"] = "pdfplumber"
            
            # Check if scan detected
            if len(text.strip()) < self.min_chars_per_page * page_count:
                metadata["scan_detected"] = True
                metadata["warnings"].append("Possible scanned PDF detected - OCR may be needed")
                
            return text, metadata
            
        except Exception as e:
            logger.warning(f"pdfplumber failed for {file_path}: {e}")
            metadata["warnings"].append(f"pdfplumber failed: {e}")
            
        # Fallback to PyPDF2
        try:
            text, page_count = self._extract_with_pypdf2(file_path)
            metadata["pages"] = page_count
            metadata["extraction_method"] = "pypdf2"
            
            if len(text.strip()) < self.min_chars_per_page * page_count:
                metadata["scan_detected"] = True
                metadata["warnings"].append("Possible scanned PDF detected - OCR may be needed")
                
            return text, metadata
            
        except Exception as e:
            logger.error(f"All PDF extraction methods failed for {file_path}: {e}")
            metadata["warnings"].append(f"pypdf2 failed: {e}")
            raise RuntimeError(f"Could not extract text from PDF: {file_path}")
    
    def _extract_with_pdfplumber(self, file_path: Path) -> Tuple[str, int]:
        """Extract text using pdfplumber (preferred method)."""
        text_parts = []
        page_count = 0
        
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_count += 1
                page_text = page.extract_text()
                if page_text:
                    # Add page separator to maintain structure
                    text_parts.append(f"\\n[PAGE {page_count}]\\n")
                    text_parts.append(page_text)
                    text_parts.append("\\n")
                    
        return "".join(text_parts), page_count
    
    def _extract_with_pypdf2(self, file_path: Path) -> Tuple[str, int]:
        """Extract text using PyPDF2 (fallback method)."""
        text_parts = []
        page_count = 0
        
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            page_count = len(pdf_reader.pages)
            
            for i, page in enumerate(pdf_reader.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(f"\\n[PAGE {i}]\\n")
                        text_parts.append(page_text)
                        text_parts.append("\\n")
                except Exception as e:
                    logger.warning(f"Failed to extract page {i}: {e}")
                    
        return "".join(text_parts), page_count
    
    def extract_pages_individually(self, file_path: str) -> List[Tuple[int, str]]:
        """
        Extract pages individually for more granular processing.
        
        Returns:
            List of (page_number, page_text) tuples
        """
        file_path = Path(file_path)
        pages = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for i, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        pages.append((i, page_text))
        except Exception as e:
            logger.error(f"Individual page extraction failed: {e}")
            
        return pages

