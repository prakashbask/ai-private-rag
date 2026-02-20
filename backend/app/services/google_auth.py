"""Google OAuth2 authentication service."""
import logging
from typing import Optional
from fastapi import HTTPException, status
from google.auth.transport.requests import Request
from google.oauth2 import id_token
from google_auth_oauthlib.flow import Flow
from sqlalchemy.orm import Session

from app.config import settings
from app.models.database import get_db_session
from app.models.user import User, UserRole
from app.services.auth import AuthService

logger = logging.getLogger(__name__)


class GoogleAuthService:
    """Google OAuth2 authentication service."""
    
    def __init__(self):
        self.client_id = settings.GOOGLE_CLIENT_ID
        self.client_secret = settings.GOOGLE_CLIENT_SECRET
        self.redirect_uri = settings.GOOGLE_REDIRECT_URI
        self.workspace_domain = settings.GOOGLE_WORKSPACE_DOMAIN
    
    def get_authorization_url(self) -> str:
        """Get Google OAuth2 authorization URL."""
        if not self.client_id or not self.client_secret:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Google OAuth2 not configured"
            )
        
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [self.redirect_uri],
                }
            },
            scopes=["openid", "https://www.googleapis.com/auth/userinfo.email", "https://www.googleapis.com/auth/userinfo.profile"],
        )
        flow.redirect_uri = self.redirect_uri
        
        authorization_url, _ = flow.authorization_url(
            access_type="offline",
            include_granted_scopes="true",
            prompt="consent",
        )
        
        return authorization_url
    
    def verify_token_and_get_user(self, code: str, db: Session) -> User:
        """Verify Google OAuth2 token and get/create user."""
        if not self.client_id or not self.client_secret:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Google OAuth2 not configured"
            )
        
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [self.redirect_uri],
                }
            },
            scopes=["openid", "https://www.googleapis.com/auth/userinfo.email", "https://www.googleapis.com/auth/userinfo.profile"],
        )
        flow.redirect_uri = self.redirect_uri
        
        # Exchange code for token
        flow.fetch_token(code=code)
        
        # Get user info
        credentials = flow.credentials
        idinfo = id_token.verify_oauth2_token(
            credentials.id_token,
            Request(),
            self.client_id
        )
        
        email = idinfo.get("email")
        name = idinfo.get("name", email)
        google_id = idinfo.get("sub")
        
        # Verify workspace domain if configured
        if self.workspace_domain:
            email_domain = email.split("@")[-1] if "@" in email else ""
            if email_domain != self.workspace_domain:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Email domain must be {self.workspace_domain}"
                )
        
        # Get or create user
        user = db.query(User).filter(User.google_id == google_id).first()
        if not user:
            user = db.query(User).filter(User.email == email).first()
            if user:
                # Update existing user with Google ID
                user.google_id = google_id
            else:
                # Create new user
                user = User(
                    email=email,
                    name=name,
                    google_id=google_id,
                    role=UserRole.USER,
                )
                db.add(user)
        else:
            # Update name if changed
            if user.name != name:
                user.name = name
        
        db.commit()
        db.refresh(user)
        
        return user


google_auth_service = GoogleAuthService()
