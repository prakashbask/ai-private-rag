"""Document ingestion service."""
import os
import logging
from typing import List, Optional, Tuple
from pathlib import Path
import PyPDF2
from docx import Document as DocxDocument
from sqlalchemy.orm import Session
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.schema import Document as LlamaDocument, TextNode

from app.config import settings
from app.models.database import get_db_session
from app.models.document import Document, DocumentChunk, DocumentType
from app.models.user import User
from app.services.storage import storage_service
from app.services.embeddings import embedding_service
from app.services.privacy_monitor import PrivacyMonitor

logger = logging.getLogger(__name__)


class IngestionService:
    """Document ingestion service."""
    
    def __init__(self):
        self.chunk_size = 512  # tokens
        self.chunk_overlap = 100  # tokens (20% overlap)
        self.node_parser = SentenceSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
        )
    
    async def ingest_document(
        self,
        file_content: bytes,
        filename: str,
        title: Optional[str],
        document_type: str,
        matter_number: Optional[str],
        user_id: int,
        db: Session
    ) -> Document:
        """Ingest a document."""
        # Validate file
        file_size = len(file_content)
        if file_size > settings.DOCUMENT_MAX_SIZE_MB * 1024 * 1024:
            raise ValueError(f"File size exceeds maximum of {settings.DOCUMENT_MAX_SIZE_MB}MB")
        
        # Calculate file hash
        file_hash = storage_service.get_file_hash(file_content)
        
        # Check for duplicate
        existing_doc = db.query(Document).filter(Document.file_hash == file_hash).first()
        if existing_doc:
            logger.warning(f"Duplicate document detected: {file_hash}")
            return existing_doc
        
        # Parse document
        file_ext = Path(filename).suffix.lower()
        if file_ext == '.pdf':
            text_chunks, metadata = self._parse_pdf(file_content)
        elif file_ext in ['.docx', '.doc']:
            text_chunks, metadata = self._parse_docx(file_content)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
        
        # Generate document summary (for Summary-Augmented Chunking)
        document_summary = self._generate_summary(text_chunks)
        
        # Create document record
        doc_title = title or filename
        document = Document(
            title=doc_title,
            document_type=document_type,
            matter_number=matter_number,
            file_path="",  # Will be set after saving
            file_name=filename,
            file_size=file_size,
            file_hash=file_hash,
            document_summary=document_summary,
            uploaded_by=user_id,
        )
        db.add(document)
        db.flush()  # Get document ID
        
        # Save file
        file_path = await storage_service.save_file(file_content, document.id, filename)
        document.file_path = file_path
        db.commit()
        
        # Generate chunks with embeddings
        await self._create_chunks(document, text_chunks, metadata, document_summary, db)
        
        logger.info(f"Document ingested successfully: {document.id} - {doc_title}")
        return document
    
    def _parse_pdf(self, file_content: bytes) -> Tuple[List[dict], dict]:
        """Parse PDF file."""
        chunks = []
        metadata = {}
        
        try:
            from io import BytesIO
            pdf_file = BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            metadata['page_count'] = len(pdf_reader.pages)
            metadata['title'] = pdf_reader.metadata.get('/Title', '') if pdf_reader.metadata else ''
            
            for page_num, page in enumerate(pdf_reader.pages, start=1):
                text = page.extract_text()
                if text.strip():
                    chunks.append({
                        'text': text,
                        'page_number': page_num,
                        'section': None,
                    })
        except Exception as e:
            logger.error(f"PDF parsing failed: {e}")
            raise ValueError(f"Failed to parse PDF: {e}")
        
        return chunks, metadata
    
    def _parse_docx(self, file_content: bytes) -> Tuple[List[dict], dict]:
        """Parse DOCX file."""
        chunks = []
        metadata = {}
        
        try:
            from io import BytesIO
            docx_file = BytesIO(file_content)
            doc = DocxDocument(docx_file)
            
            metadata['paragraph_count'] = len(doc.paragraphs)
            
            current_section = None
            page_number = 1  # DOCX doesn't have page numbers, estimate
            
            for para in doc.paragraphs:
                text = para.text.strip()
                if not text:
                    continue
                
                # Detect section headings
                if para.style.name.startswith('Heading'):
                    current_section = text
                    continue
                
                chunks.append({
                    'text': text,
                    'page_number': page_number,
                    'section': current_section,
                })
                
                # Estimate page breaks (rough approximation)
                if len(text) > 500:
                    page_number += 1
        except Exception as e:
            logger.error(f"DOCX parsing failed: {e}")
            raise ValueError(f"Failed to parse DOCX: {e}")
        
        return chunks, metadata
    
    def _generate_summary(self, chunks: List[dict]) -> str:
        """Generate document summary for Summary-Augmented Chunking."""
        # Simple summary: concatenate first few chunks
        # In production, use LLM to generate proper summary
        summary_chunks = chunks[:3]
        summary_text = "\n\n".join([chunk['text'][:500] for chunk in summary_chunks])
        return summary_text[:1000]  # Limit summary length
    
    async def _create_chunks(
        self,
        document: Document,
        text_chunks: List[dict],
        metadata: dict,
        document_summary: str,
        db: Session
    ):
        """Create document chunks with embeddings."""
        # Prepare texts for chunking (using LlamaIndex's semantic chunker)
        texts = [chunk['text'] for chunk in text_chunks]
        
        # Use LlamaIndex for semantic chunking
        llama_docs = [LlamaDocument(text=text) for text in texts]
        nodes = self.node_parser.get_nodes_from_documents(llama_docs)
        
        # Prepare chunk texts with Summary-Augmented Chunking
        chunk_texts = []
        chunk_metadata_list = []
        
        for i, node in enumerate(nodes):
            chunk_text = node.text
            
            # Add document summary context (SAC)
            if document_summary:
                chunk_text = f"Document Summary: {document_summary}\n\n{chunk_text}"
            
            chunk_texts.append(chunk_text)
            
            # Find original metadata
            original_chunk = text_chunks[i] if i < len(text_chunks) else text_chunks[-1]
            chunk_metadata_list.append({
                'page_number': original_chunk.get('page_number'),
                'section': original_chunk.get('section'),
                'chunk_index': i,
            })
        
        # Generate embeddings
        embeddings = embedding_service.generate_embeddings(chunk_texts, document.uploaded_by)
        
        # Create chunk records
        for i, (chunk_text, embedding, chunk_meta) in enumerate(zip(chunk_texts, embeddings, chunk_metadata_list)):
            chunk = DocumentChunk(
                document_id=document.id,
                chunk_text=chunk_text,
                embedding=embedding,  # pgvector will handle this
                chunk_index=chunk_meta['chunk_index'],
                page_number=chunk_meta['page_number'],
                section=chunk_meta['section'],
                document_summary_context=document_summary,
                metadata=chunk_meta,
            )
            db.add(chunk)
        
        db.commit()
        logger.info(f"Created {len(chunk_texts)} chunks for document {document.id}")


ingestion_service = IngestionService()
