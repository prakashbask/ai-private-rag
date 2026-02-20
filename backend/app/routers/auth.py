"""Authentication routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
import logging

from app.models.database import get_db
from app.models.user import User, UserRole
from app.services.auth import AuthService

logger = logging.getLogger(__name__)

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")


class Token(BaseModel):
    """Token response model."""
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """User response model."""
    id: int
    email: str
    name: str
    role: str
    
    class Config:
        from_attributes = True


@router.post("/login", response_model=Token)
async def login(email: EmailStr, password: str, db: Session = Depends(get_db)):
    """Login endpoint (for local auth)."""
    # TODO: Implement local authentication
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Local authentication not yet implemented"
    )


@router.get("/google")
async def google_auth():
    """Initiate Google OAuth2 flow."""
    from app.services.google_auth import google_auth_service
    try:
        auth_url = google_auth_service.get_authorization_url()
        return {"authorization_url": auth_url}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to initiate Google OAuth2: {str(e)}"
        )


@router.get("/google/callback", response_model=Token)
async def google_callback(code: str, db: Session = Depends(get_db)):
    """Google OAuth2 callback."""
    from app.services.google_auth import google_auth_service
    from app.services.auth import AuthService
    
    try:
        user = google_auth_service.verify_token_and_get_user(code, db)
        
        # Create access token
        access_token = AuthService.create_access_token(data={"sub": user.id})
        
        return Token(access_token=access_token, token_type="bearer")
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Google OAuth2 callback failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to authenticate with Google"
        )


@router.get("/me", response_model=UserResponse)
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """Get current user."""
    # TODO: Implement token validation
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Token validation not yet implemented"
    )
