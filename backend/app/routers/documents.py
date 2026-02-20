"""Document management routes."""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from app.models.database import get_db
from app.models.document import Document
from app.services.auth import get_current_user
from app.services.ingestion import ingestion_service
from app.utils.validation import validate_filename, sanitize_filename, validate_document_type, validate_matter_number
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class DocumentResponse(BaseModel):
    """Document response model."""
    id: int
    title: str
    document_type: str
    matter_number: Optional[str]
    file_name: str
    upload_date: datetime
    
    class Config:
        from_attributes = True


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    title: Optional[str] = Form(None),
    document_type: str = Form("other"),
    matter_number: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Upload a document."""
    # Validate and sanitize filename
    if not file.filename:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Filename is required"
        )
    
    if not validate_filename(file.filename):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid filename"
        )
    
    sanitized_filename = sanitize_filename(file.filename)
    
    # Validate file type
    file_ext = sanitized_filename.split('.')[-1].lower() if '.' in sanitized_filename else ''
    if file_ext not in ['pdf', 'docx', 'doc']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type: {file_ext}. Only PDF and DOCX are supported."
        )
    
    # Validate document type
    if not validate_document_type(document_type):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid document type"
        )
    
    # Validate matter number
    if matter_number and not validate_matter_number(matter_number):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid matter number format"
        )
    
    # Read file content
    file_content = await file.read()
    
        # Ingest document
        try:
            document = await ingestion_service.ingest_document(
                file_content=file_content,
                filename=sanitized_filename,
                title=title,
                document_type=document_type,
                matter_number=matter_number,
                user_id=current_user.id,
                db=db
            )
            return document
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Document upload failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload document"
        )


@router.get("/", response_model=List[DocumentResponse])
async def list_documents(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """List documents."""
    documents = db.query(Document).filter(Document.is_active == True).offset(skip).limit(limit).all()
    return documents


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Get a document by ID."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    return document


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Delete a document."""
    document = db.query(Document).filter(Document.id == document_id).first()
    if not document:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document not found"
        )
    
    # Soft delete
    document.is_active = False
    db.commit()
    
    # Delete file from storage
    from app.services.storage import storage_service
    storage_service.delete_file(document.id, document.file_name)
    
    return {"message": "Document deleted successfully"}
