"""File storage service."""
import os
import hashlib
import aiofiles
from pathlib import Path
from typing import BinaryIO
from app.config import settings


class StorageService:
    """File storage service."""
    
    def __init__(self):
        self.storage_path = Path(settings.DOCUMENT_STORAGE_PATH)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.storage_path.chmod(0o700)  # Restrict permissions
    
    def get_file_path(self, document_id: int, filename: str) -> Path:
        """Get file path for a document."""
        doc_dir = self.storage_path / str(document_id)
        doc_dir.mkdir(parents=True, exist_ok=True)
        doc_dir.chmod(0o700)
        return doc_dir / filename
    
    async def save_file(self, file_content: bytes, document_id: int, filename: str) -> str:
        """Save file to storage."""
        file_path = self.get_file_path(document_id, filename)
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        file_path.chmod(0o600)  # Restrict permissions
        return str(file_path)
    
    def get_file_hash(self, file_content: bytes) -> str:
        """Calculate SHA-256 hash of file content."""
        return hashlib.sha256(file_content).hexdigest()
    
    def delete_file(self, document_id: int, filename: str) -> bool:
        """Delete file from storage."""
        file_path = self.get_file_path(document_id, filename)
        if file_path.exists():
            file_path.unlink()
            return True
        return False
    
    def file_exists(self, document_id: int, filename: str) -> bool:
        """Check if file exists."""
        file_path = self.get_file_path(document_id, filename)
        return file_path.exists()


storage_service = StorageService()
