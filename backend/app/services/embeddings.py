"""Embedding generation service."""
import os
import logging
from typing import List, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
from app.config import settings
from app.services.privacy_monitor import PrivacyMonitor

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Embedding generation service."""
    
    def __init__(self):
        self.model = None
        self.model_name = settings.EMBEDDING_MODEL_NAME
        self.dimension = settings.EMBEDDING_DIMENSION
        self.use_openai = settings.USE_OPENAI_EMBEDDINGS
        self._load_model()
    
    def _load_model(self):
        """Load embedding model."""
        if self.use_openai:
            logger.warning("Using OpenAI embeddings - data will be sent externally")
            # OpenAI embeddings will be handled separately
            return
        
        try:
            # Disable telemetry
            os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
            os.environ["DO_NOT_TRACK"] = "1"
            
            logger.info(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            logger.info("Embedding model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise
    
    def generate_embeddings(self, texts: List[str], user_id: Optional[int] = None) -> List[List[float]]:
        """Generate embeddings for texts."""
        if self.use_openai:
            return self._generate_openai_embeddings(texts, user_id)
        else:
            return self._generate_local_embeddings(texts)
    
    def _generate_local_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings using local model."""
        if self.model is None:
            raise RuntimeError("Embedding model not loaded")
        
        embeddings = self.model.encode(
            texts,
            batch_size=32,
            show_progress_bar=False,
            normalize_embeddings=True,  # Normalize for cosine similarity
        )
        
        return embeddings.tolist()
    
    def _generate_openai_embeddings(self, texts: List[str], user_id: Optional[int] = None) -> List[List[float]]:
        """Generate embeddings using OpenAI API."""
        import openai
        from app.config import settings
        
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key not configured")
        
        # Log external API call
        PrivacyMonitor.log_external_api_call(
            user_id=user_id,
            api_provider="openai",
            endpoint="embeddings",
            data_summary=f"Generated embeddings for {len(texts)} texts",
        )
        
        try:
            client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.embeddings.create(
                model=settings.OPENAI_EMBEDDING_MODEL,
                input=texts,
            )
            
            embeddings = [item.embedding for item in response.data]
            return embeddings
        except Exception as e:
            logger.error(f"OpenAI embedding generation failed: {e}")
            raise
    
    def get_dimension(self) -> int:
        """Get embedding dimension."""
        if self.use_openai:
            return settings.OPENAI_EMBEDDING_DIMENSION
        return self.dimension


embedding_service = EmbeddingService()
