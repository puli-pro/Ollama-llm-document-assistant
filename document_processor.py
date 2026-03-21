"""
Document Processor Module
Handles text extraction from PDF, DOCX, and TXT files
"""

import os
import logging
from pathlib import Path
from typing import Optional, Dict, List
import re

# Import required libraries with error handling
# Support both `pypdf` and `PyPDF2` package names.
try:
    import pypdf as _pdf_lib
except ImportError:
    _pdf_lib = None

if _pdf_lib is None:
    try:
        import PyPDF2 as _pdf_lib
    except ImportError:
        _pdf_lib = None
        logging.warning("Neither pypdf nor PyPDF2 is installed. PDF processing will be disabled.")

try:
    from docx import Document
except ImportError:
    Document = None
    logging.warning("python-docx not installed. DOCX processing will be disabled.")

from config import ALLOWED_DOCUMENT_EXTENSIONS, DOCUMENTS_DIR

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """
    Handles text extraction from various document formats
    """
    
    def __init__(self):
        self.supported_formats = self._get_supported_formats()
    
    def _get_supported_formats(self) -> Dict[str, bool]:
        """Determine which document formats are supported based on available libraries"""
        formats = {
            '.pdf': _pdf_lib is not None,
            '.docx': Document is not None,
            '.txt': True  # Always supported
        }
        return formats
    
    def extract_text_from_file(self, file_path: str) -> Optional[str]:
        """
        Extract text from a document file
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Extracted text or None if extraction failed
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            logger.error(f"File not found: {file_path}")
            return None
        
        file_extension = file_path.suffix.lower()
        
        if file_extension not in ALLOWED_DOCUMENT_EXTENSIONS:
            logger.error(f"Unsupported file format: {file_extension}")
            return None
        
        if not self.supported_formats.get(file_extension, False):
            logger.error(f"File format {file_extension} is not supported due to missing dependencies")
            return None
        
        try:
            if file_extension == '.pdf':
                return self._extract_from_pdf(file_path)
            elif file_extension == '.docx':
                return self._extract_from_docx(file_path)
            elif file_extension == '.txt':
                return self._extract_from_txt(file_path)
            else:
                logger.error(f"Unsupported file format: {file_extension}")
                return None
                
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}")
            return None
    
    def _extract_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF file"""
        if _pdf_lib is None:
            raise ImportError("PDF library not available (install pypdf or PyPDF2)")
        
        text_parts = []
        
        with open(file_path, 'rb') as file:
            pdf_reader = _pdf_lib.PdfReader(file)
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                try:
                    page_text = page.extract_text()
                    if page_text.strip():
                        text_parts.append(f"--- Page {page_num} ---\n{page_text}")
                except Exception as e:
                    logger.warning(f"Error extracting text from page {page_num}: {str(e)}")
                    continue
        
        return "\n\n".join(text_parts)
    
    def _extract_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX file"""
        if Document is None:
            raise ImportError("python-docx library not available")
        
        doc = Document(file_path)
        text_parts = []
        
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        # Extract text from tables
        for table in doc.tables:
            table_text = []
            for row in table.rows:
                row_text = []
                for cell in row.cells:
                    if cell.text.strip():
                        row_text.append(cell.text.strip())
                if row_text:
                    table_text.append(" | ".join(row_text))
            if table_text:
                text_parts.append("\n".join(table_text))
        
        return "\n\n".join(text_parts)
    
    def _extract_from_txt(self, file_path: Path) -> str:
        """Extract text from TXT file"""
        try:
            # Try UTF-8 first
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            try:
                # Try with different encoding
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except Exception as e:
                logger.error(f"Error reading text file {file_path}: {str(e)}")
                raise
    
    def extract_urls_from_text(self, text: str) -> List[str]:
        """
        Extract URLs from text content
        
        Args:
            text: Text content to search for URLs
            
        Returns:
            List of found URLs
        """
        # URL regex pattern
        url_pattern = r'https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:[\w.])*)?)?'
        
        urls = re.findall(url_pattern, text, re.IGNORECASE)
        return list(set(urls))  # Remove duplicates
    
    def process_document_with_urls(self, file_path: str) -> Dict[str, any]:
        """
        Process a document and extract both text and URLs
        
        Args:
            file_path: Path to the document file
            
        Returns:
            Dictionary containing extracted text and URLs
        """
        text = self.extract_text_from_file(file_path)
        
        if text is None:
            return {
                'text': '',
                'urls': [],
                'success': False,
                'error': 'Failed to extract text from document'
            }
        
        urls = self.extract_urls_from_text(text)
        
        return {
            'text': text,
            'urls': urls,
            'success': True,
            'error': None
        }
    
    def get_supported_formats_info(self) -> Dict[str, bool]:
        """Get information about supported document formats"""
        return self.supported_formats.copy()


# Utility function for batch processing
def process_multiple_documents(file_paths: List[str]) -> Dict[str, Dict]:
    """
    Process multiple documents and return combined results
    
    Args:
        file_paths: List of file paths to process
        
    Returns:
        Dictionary with file paths as keys and processing results as values
    """
    processor = DocumentProcessor()
    results = {}
    
    for file_path in file_paths:
        results[file_path] = processor.process_document_with_urls(file_path)
    
    return results 