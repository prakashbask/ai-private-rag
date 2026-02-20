"""Rate limiting middleware."""
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp
from collections import defaultdict
from datetime import datetime, timedelta
from app.config import settings
import time

# Simple in-memory rate limiter (use Redis for production)
rate_limit_store = defaultdict(list)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware."""
    
    def __init__(self, app: ASGIApp):
        super().__init__(app)
        self.enabled = settings.RATE_LIMIT_ENABLED
        self.requests_per_minute = settings.RATE_LIMIT_PER_MINUTE
    
    async def dispatch(self, request: Request, call_next):
        """Process request with rate limiting."""
        if not self.enabled:
            return await call_next(request)
        
        # Get client identifier
        client_id = request.client.host if request.client else "unknown"
        
        # Clean old entries
        now = time.time()
        cutoff = now - 60  # Last minute
        rate_limit_store[client_id] = [
            timestamp for timestamp in rate_limit_store[client_id]
            if timestamp > cutoff
        ]
        
        # Check rate limit
        if len(rate_limit_store[client_id]) >= self.requests_per_minute:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded: {self.requests_per_minute} requests per minute"
            )
        
        # Record request
        rate_limit_store[client_id].append(now)
        
        response = await call_next(request)
        return response
