"""RAG query engine with hybrid search and citations."""
import logging
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, text
import numpy as np

from app.config import settings
from app.models.database import get_db_session
from app.models.document import Document, DocumentChunk
from app.models.audit import QueryLog, DocumentAccessLog
from app.services.embeddings import embedding_service
from app.services.llm_service import llm_service
from app.services.reranker import reranker_service

logger = logging.getLogger(__name__)


class RAGEngine:
    """RAG query engine with hybrid search."""
    
    def __init__(self):
        self.top_k = settings.RETRIEVAL_TOP_K
        self.top_n = settings.RETRIEVAL_TOP_N
        self.confidence_threshold = settings.RETRIEVAL_CONFIDENCE_THRESHOLD
        self.vector_weight = settings.HYBRID_SEARCH_VECTOR_WEIGHT
        self.metadata_weight = settings.HYBRID_SEARCH_METADATA_WEIGHT
        self.fulltext_weight = settings.HYBRID_SEARCH_FULLTEXT_WEIGHT
    
    def query(
        self,
        query_text: str,
        user_id: Optional[int] = None,
        filters: Optional[dict] = None,
        db: Optional[Session] = None
    ) -> dict:
        """Execute RAG query."""
        if db is None:
            db = get_db_session()
        
        try:
            import time
            start_time = time.time()
            
            # Generate query embedding
            query_embedding = embedding_service.generate_embeddings([query_text], user_id)[0]
            
            # Hybrid search
            chunks = self._hybrid_search(query_text, query_embedding, filters, db)
            
            if not chunks:
                return {
                    "answer": "No matching precedent/document found",
                    "citations": [],
                    "confidence": 0.0,
                    "sources_found": False,
                }
            
            # Re-ranking
            reranked_chunks = self._rerank_chunks(query_text, chunks)
            
            # Filter by confidence threshold
            filtered_chunks = [
                chunk for chunk in reranked_chunks
                if chunk['score'] >= self.confidence_threshold
            ]
            
            if not filtered_chunks:
                return {
                    "answer": "No matching precedent/document found",
                    "citations": [],
                    "confidence": 0.0,
                    "sources_found": False,
                }
            
            # Generate answer with citations
            answer, citations = self._generate_answer(query_text, filtered_chunks, user_id)
            
            # Log query
            response_time_ms = int((time.time() - start_time) * 1000)
            self._log_query(query_text, answer, filtered_chunks, user_id, response_time_ms, db)
            
            return {
                "answer": answer,
                "citations": citations,
                "confidence": filtered_chunks[0]['score'] if filtered_chunks else 0.0,
                "sources_found": True,
            }
        finally:
            if db:
                db.close()
    
    def _hybrid_search(
        self,
        query_text: str,
        query_embedding: List[float],
        filters: Optional[dict],
        db: Session
    ) -> List[dict]:
        """Perform hybrid search combining vector, metadata, and full-text."""
        # Convert embedding to numpy array for pgvector
        import numpy as np
        embedding_array = np.array(query_embedding)
        
        # Vector similarity search
        vector_results = self._vector_search(embedding_array, filters, db)
        
        # Full-text search
        fulltext_results = self._fulltext_search(query_text, filters, db)
        
        # Combine results with weights
        combined_scores = {}
        
        # Add vector scores
        for chunk_id, score in vector_results.items():
            combined_scores[chunk_id] = combined_scores.get(chunk_id, 0.0) + score * self.vector_weight
        
        # Add full-text scores
        for chunk_id, score in fulltext_results.items():
            combined_scores[chunk_id] = combined_scores.get(chunk_id, 0.0) + score * self.fulltext_weight
        
        # Get top K chunks
        sorted_chunks = sorted(combined_scores.items(), key=lambda x: x[1], reverse=True)
        top_chunk_ids = [chunk_id for chunk_id, _ in sorted_chunks[:self.top_k]]
        
        # Fetch chunks with metadata
        chunks = db.query(DocumentChunk).filter(DocumentChunk.id.in_(top_chunk_ids)).all()
        documents = db.query(Document).filter(Document.id.in_([c.document_id for c in chunks])).all()
        doc_map = {doc.id: doc for doc in documents}
        
        # Build result list
        result = []
        for chunk in chunks:
            doc = doc_map[chunk.document_id]
            result.append({
                'chunk_id': chunk.id,
                'document_id': chunk.document_id,
                'document_title': doc.title,
                'chunk_text': chunk.chunk_text,
                'page_number': chunk.page_number,
                'section': chunk.section,
                'score': combined_scores.get(chunk.id, 0.0),
            })
        
        return result
    
    def _vector_search(
        self,
        query_embedding: np.ndarray,
        filters: Optional[dict],
        db: Session
    ) -> dict:
        """Vector similarity search using pgvector."""
        # Set ef_search for HNSW
        db.execute(text(f"SET LOCAL pgvector.hnsw.ef_search = {settings.PGVECTOR_HNSW_EF_SEARCH}"))
        
        # Convert numpy array to list for pgvector
        embedding_list = query_embedding.tolist()
        
        # Format embedding as PostgreSQL array string
        embedding_str = '[' + ','.join(map(str, embedding_list)) + ']'
        
        # Build query using pgvector cosine distance operator (<=>)
        # Use raw SQL for pgvector cosine distance
        sql_query = text("""
            SELECT dc.id, 1 - (dc.embedding <=> :embedding::vector) as similarity
            FROM document_chunks dc
            JOIN documents d ON dc.document_id = d.id
            WHERE d.is_active = true
            ORDER BY dc.embedding <=> :embedding::vector
            LIMIT :limit
        """)
        
        results = db.execute(
            sql_query,
            {"embedding": embedding_str, "limit": self.top_k}
        )
        
        # Convert to dict format
        scores = {row.id: float(row.similarity) for row in results}
        return scores
        
        # Apply filters
        if filters:
            if 'document_type' in filters:
                query = query.filter(Document.document_type == filters['document_type'])
            if 'matter_number' in filters:
                query = query.filter(Document.matter_number == filters['matter_number'])
        
    
    def _fulltext_search(
        self,
        query_text: str,
        filters: Optional[dict],
        db: Session
    ) -> dict:
        """Full-text search using PostgreSQL."""
        # Build tsquery
        tsquery = query_text.replace(' ', ' & ')
        
        # Build query
        query = db.query(
            DocumentChunk.id,
            func.ts_rank(
                func.to_tsvector('english', DocumentChunk.chunk_text),
                func.to_tsquery('english', tsquery)
            ).label('rank')
        ).join(Document).filter(Document.is_active == True)
        
        # Apply filters
        if filters:
            if 'document_type' in filters:
                query = query.filter(Document.document_type == filters['document_type'])
            if 'matter_number' in filters:
                query = query.filter(Document.matter_number == filters['matter_number'])
        
        # Get results using text search
        results = query.filter(
            func.to_tsvector('english', DocumentChunk.chunk_text).op('@@')(func.to_tsquery('english', tsquery))
        ).limit(self.top_k).all()
        
        # Normalize scores
        max_rank = max([row.rank for row in results]) if results else 1.0
        scores = {row.id: float(row.rank / max_rank) if max_rank > 0 else 0.0 for row in results}
        return scores
    
    def _rerank_chunks(self, query: str, chunks: List[dict]) -> List[dict]:
        """Re-rank chunks using cross-encoder."""
        if not chunks:
            return []
        
        # Extract texts
        texts = [chunk['chunk_text'] for chunk in chunks]
        
        # Re-rank
        try:
            ranked_indices = reranker_service.rerank(query, texts, self.top_n)
            
            # Reorder chunks by ranking
            reranked = []
            for idx, score in ranked_indices:
                chunk = chunks[idx].copy()
                chunk['score'] = float(score)
                reranked.append(chunk)
            
            return reranked
        except Exception as e:
            logger.error(f"Re-ranking failed: {e}")
            # Return original chunks if re-ranking fails
            return chunks[:self.top_n]
    
    def _generate_answer(
        self,
        query: str,
        chunks: List[dict],
        user_id: Optional[int]
    ) -> Tuple[str, List[dict]]:
        """Generate answer using LLM with citations."""
        # Build context from chunks
        context_parts = []
        citations = []
        
        for i, chunk in enumerate(chunks):
            doc_ref = f"[{chunk['document_title']}"
            if chunk['page_number']:
                doc_ref += f", Page {chunk['page_number']}"
            if chunk['section']:
                doc_ref += f", Section {chunk['section']}"
            doc_ref += "]"
            
            context_parts.append(f"Document {i+1} {doc_ref}:\n{chunk['chunk_text']}")
            citations.append({
                'document_id': chunk['document_id'],
                'document_title': chunk['document_title'],
                'page_number': chunk['page_number'],
                'section': chunk['section'],
                'chunk_text': chunk['chunk_text'][:200] + "..." if len(chunk['chunk_text']) > 200 else chunk['chunk_text'],
                'score': chunk['score'],
            })
        
        context = "\n\n".join(context_parts)
        
        # Generate answer
        answer = llm_service.generate_response(query, context, user_id)
        
        return answer, citations
    
    def _log_query(
        self,
        query_text: str,
        answer: str,
        chunks: List[dict],
        user_id: Optional[int],
        response_time_ms: int,
        db: Session
    ):
        """Log query for audit."""
        try:
            document_ids = list(set([chunk['document_id'] for chunk in chunks]))
            retrieval_scores = {chunk['chunk_id']: chunk['score'] for chunk in chunks}
            
            query_log = QueryLog(
                user_id=user_id,
                query_text=query_text,
                response_text=answer,
                documents_accessed=document_ids,
                retrieval_scores=retrieval_scores,
                response_time_ms=response_time_ms,
            )
            db.add(query_log)
            
            # Log document access
            for doc_id in document_ids:
                access_log = DocumentAccessLog(
                    user_id=user_id,
                    document_id=doc_id,
                    access_type='query',
                )
                db.add(access_log)
            
            db.commit()
        except Exception as e:
            logger.error(f"Failed to log query: {e}")
            db.rollback()


rag_engine = RAGEngine()
