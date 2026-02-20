"""Admin routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.models.database import get_db
from app.models.user import User, UserRole
from app.models.audit import QueryLog, DocumentAccessLog, ExternalAPIAuditLog
from app.services.auth import get_current_user, require_admin

router = APIRouter()


@router.get("/users")
async def list_users(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """List all users (admin only)."""
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.get("/audit/queries")
async def get_query_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """Get query logs (admin only)."""
    logs = db.query(QueryLog).order_by(QueryLog.timestamp.desc()).offset(skip).limit(limit).all()
    return logs


@router.get("/audit/document-access")
async def get_document_access_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """Get document access logs (admin only)."""
    logs = db.query(DocumentAccessLog).order_by(DocumentAccessLog.timestamp.desc()).offset(skip).limit(limit).all()
    return logs


@router.get("/audit/external-apis")
async def get_external_api_logs(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user = Depends(require_admin)
):
    """Get external API audit logs (admin only)."""
    logs = db.query(ExternalAPIAuditLog).order_by(ExternalAPIAuditLog.timestamp.desc()).offset(skip).limit(limit).all()
    return logs


@router.get("/privacy/status")
async def get_privacy_status(
    current_user = Depends(require_admin)
):
    """Get privacy status (admin only)."""
    from app.config import settings
    return {
        "privacy_mode": settings.PRIVACY_MODE,
        "block_outbound_connections": settings.BLOCK_OUTBOUND_CONNECTIONS,
        "disable_telemetry": settings.DISABLE_TELEMETRY,
        "use_openai_embeddings": settings.USE_OPENAI_EMBEDDINGS,
        "use_openai_llm": settings.USE_OPENAI_LLM,
        "use_cohere_rerank": settings.USE_COHERE_RERANK,
        "enable_google_drive_sync": settings.ENABLE_GOOGLE_DRIVE_SYNC,
    }
