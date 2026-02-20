"""Input validation utilities."""
import re
from typing import Optional
from pathlib import Path


def validate_filename(filename: str) -> bool:
    """Validate filename to prevent path traversal."""
    # Check for path traversal attempts
    if '..' in filename or '/' in filename or '\\' in filename:
        return False
    
    # Check for valid file extension
    valid_extensions = ['.pdf', '.docx', '.doc']
    file_ext = Path(filename).suffix.lower()
    return file_ext in valid_extensions


def sanitize_filename(filename: str) -> str:
    """Sanitize filename."""
    # Remove path components
    filename = Path(filename).name
    
    # Remove dangerous characters
    filename = re.sub(r'[<>:"|?*]', '', filename)
    
    return filename


def validate_document_type(doc_type: str) -> bool:
    """Validate document type."""
    valid_types = ['brief', 'memo', 'contract', 'case_summary', 'research', 'other']
    return doc_type.lower() in valid_types


def validate_matter_number(matter_number: Optional[str]) -> bool:
    """Validate matter number format."""
    if matter_number is None:
        return True
    
    # Allow alphanumeric and common separators
    pattern = r'^[A-Za-z0-9\-_/]+$'
    return bool(re.match(pattern, matter_number))
