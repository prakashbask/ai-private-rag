"""Security middleware for input validation and sanitization."""
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
import re
import logging

logger = logging.getLogger(__name__)


class SecurityMiddleware(BaseHTTPMiddleware):
    """Security middleware for input validation."""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        # SQL injection patterns
        self.sql_injection_patterns = [
            r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|EXECUTE)\b)",
            r"(--|#|/\*|\*/)",
            r"(\b(UNION|OR|AND)\s+\d+\s*=\s*\d+)",
        ]
        # XSS patterns
        self.xss_patterns = [
            r"<script[^>]*>.*?</script>",
            r"javascript:",
            r"on\w+\s*=",
        ]
    
    async def dispatch(self, request: Request, call_next):
        """Process request through security middleware."""
        # Validate query parameters
        for key, value in request.query_params.items():
            if isinstance(value, str):
                if self._contains_sql_injection(value):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Invalid input detected"
                    )
                if self._contains_xss(value):
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Invalid input detected"
                    )
        
        response = await call_next(request)
        return response
    
    def _contains_sql_injection(self, text: str) -> bool:
        """Check for SQL injection patterns."""
        text_upper = text.upper()
        for pattern in self.sql_injection_patterns:
            if re.search(pattern, text_upper, re.IGNORECASE):
                return True
        return False
    
    def _contains_xss(self, text: str) -> bool:
        """Check for XSS patterns."""
        for pattern in self.xss_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
