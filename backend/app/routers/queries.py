"""Query routes for RAG."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
import logging

from app.models.database import get_db
from app.services.auth import get_current_user

logger = logging.getLogger(__name__)

router = APIRouter()


class QueryRequest(BaseModel):
    """Query request model."""
    query: str
    top_k: Optional[int] = None


class Citation(BaseModel):
    """Citation model."""
    document_id: int
    document_title: str
    page_number: Optional[int]
    section: Optional[str]
    chunk_text: str
    score: float


class QueryResponse(BaseModel):
    """Query response model."""
    answer: str
    citations: List[Citation]
    confidence: float
    sources_found: bool


@router.post("/", response_model=QueryResponse)
async def query(
    request: QueryRequest,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """Query the RAG system."""
    from app.services.rag_engine import rag_engine
    
    try:
        result = rag_engine.query(
            query_text=request.query,
            user_id=current_user.id,
            db=db
        )
        return result
    except Exception as e:
        logger.error(f"Query failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process query"
        )
