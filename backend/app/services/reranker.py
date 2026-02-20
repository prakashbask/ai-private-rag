"""Re-ranking service."""
import os
import logging
from typing import List, Tuple
import numpy as np
from app.config import settings
from app.services.privacy_monitor import PrivacyMonitor

logger = logging.getLogger(__name__)


class RerankerService:
    """Re-ranking service."""
    
    def __init__(self):
        self.use_cohere = settings.USE_COHERE_RERANK
        self.model = None
        if not self.use_cohere:
            self._load_local_model()
    
    def _load_local_model(self):
        """Load local cross-encoder model."""
        try:
            from sentence_transformers import CrossEncoder
            os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
            os.environ["DO_NOT_TRACK"] = "1"
            
            logger.info(f"Loading re-ranker model: {settings.RERANKER_MODEL_NAME}")
            self.model = CrossEncoder(settings.RERANKER_MODEL_NAME)
            logger.info("Re-ranker model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load re-ranker model: {e}")
            raise
    
    def rerank(
        self,
        query: str,
        documents: List[str],
        top_k: int,
        user_id: int = None
    ) -> List[Tuple[int, float]]:
        """Re-rank documents by relevance to query."""
        if self.use_cohere:
            return self._rerank_cohere(query, documents, top_k, user_id)
        else:
            return self._rerank_local(query, documents, top_k)
    
    def _rerank_local(self, query: str, documents: List[str], top_k: int) -> List[Tuple[int, float]]:
        """Re-rank using local cross-encoder model."""
        if self.model is None:
            raise RuntimeError("Re-ranker model not loaded")
        
        # Create query-document pairs
        pairs = [[query, doc] for doc in documents]
        
        # Get scores
        scores = self.model.predict(pairs)
        
        # Sort by score (descending)
        ranked_indices = sorted(
            enumerate(scores),
            key=lambda x: x[1],
            reverse=True
        )
        
        # Return top_k
        return ranked_indices[:top_k]
    
    def _rerank_cohere(self, query: str, documents: List[str], top_k: int, user_id: int) -> List[Tuple[int, float]]:
        """Re-rank using Cohere API."""
        import cohere
        
        if not settings.COHERE_API_KEY:
            raise ValueError("Cohere API key not configured")
        
        # Log external API call
        PrivacyMonitor.log_external_api_call(
            user_id=user_id,
            api_provider="cohere",
            endpoint="rerank",
            data_summary=f"Re-ranked {len(documents)} documents for query",
        )
        
        try:
            client = cohere.Client(api_key=settings.COHERE_API_KEY)
            response = client.rerank(
                model=settings.COHERE_RERANK_MODEL,
                query=query,
                documents=documents,
                top_n=top_k,
            )
            
            # Convert to (index, score) tuples
            results = [(result.index, result.relevance_score) for result in response.results]
            return results
        except Exception as e:
            logger.error(f"Cohere re-ranking failed: {e}")
            raise


reranker_service = RerankerService()
