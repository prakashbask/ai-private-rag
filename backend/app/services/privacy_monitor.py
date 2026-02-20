"""Privacy monitoring service."""
import logging
from typing import Optional
from sqlalchemy.orm import Session
from app.models.database import get_db_session
from app.models.audit import ExternalAPIAuditLog

logger = logging.getLogger(__name__)


class PrivacyMonitor:
    """Privacy monitoring service."""
    
    @staticmethod
    def log_external_api_call(
        user_id: Optional[int],
        api_provider: str,
        endpoint: str,
        data_summary: str,
        response_status: Optional[int] = None
    ):
        """Log external API call for audit."""
        try:
            db = get_db_session()
            audit_log = ExternalAPIAuditLog(
                user_id=user_id,
                api_provider=api_provider,
                endpoint=endpoint,
                data_summary=data_summary,
                response_status=response_status,
            )
            db.add(audit_log)
            db.commit()
            db.close()
            
            logger.warning(
                f"External API call logged: {api_provider} - {endpoint} "
                f"(User: {user_id})"
            )
        except Exception as e:
            logger.error(f"Failed to log external API call: {e}")
    
    @staticmethod
    def check_privacy_mode() -> str:
        """Check current privacy mode."""
        from app.config import settings
        return settings.PRIVACY_MODE
    
    @staticmethod
    def validate_external_api_usage(api_name: str) -> bool:
        """Validate if external API usage is allowed."""
        from app.config import settings
        
        if settings.PRIVACY_MODE == "strict":
            return False
        
        if settings.PRIVACY_MODE == "standard":
            # Check specific opt-in flags
            if api_name == "openai_embeddings":
                return settings.USE_OPENAI_EMBEDDINGS
            elif api_name == "openai_llm":
                return settings.USE_OPENAI_LLM
            elif api_name == "cohere_rerank":
                return settings.USE_COHERE_RERANK
            elif api_name == "google_drive":
                return settings.ENABLE_GOOGLE_DRIVE_SYNC
        
        return True  # Permissive mode
