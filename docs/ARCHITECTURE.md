# Architecture Overview

## System Components

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Frontend  │────▶│   Backend    │────▶│  PostgreSQL │
│   (React)   │     │   (FastAPI)  │     │  + pgvector │
└─────────────┘     └──────────────┘     └─────────────┘
                            │
                            ├────▶┌─────────────┐
                            │     │   Ollama/   │
                            │     │    vLLM     │
                            │     └─────────────┘
                            │
                            └────▶┌─────────────┐
                                  │  Document   │
                                  │   Storage   │
                                  └─────────────┘
```

## Data Flow

### Document Ingestion

1. User uploads document via web UI
2. Backend receives file and validates
3. Document is parsed (PDF/DOCX) into text chunks
4. Chunks are processed with Summary-Augmented Chunking (SAC)
5. Embeddings are generated (local or OpenAI)
6. Chunks and embeddings stored in PostgreSQL with pgvector
7. Original file saved to secure storage

### Query Processing

1. User submits query
2. Query embedding generated
3. Hybrid search performed:
   - Vector similarity search (pgvector)
   - Metadata filtering
   - Full-text search (PostgreSQL)
4. Top-K candidates retrieved
5. Re-ranking applied (cross-encoder or Cohere)
6. Top-N chunks selected above confidence threshold
7. LLM generates answer with citations
8. Response returned with source references
9. Query logged for audit

## Security Architecture

- **Authentication**: Google OAuth2 with workspace domain restriction
- **Authorization**: JWT tokens with role-based access control
- **Encryption**: TLS/HTTPS for data in transit, optional AES-256 for files at rest
- **Network Isolation**: Docker internal network, configurable outbound blocking
- **Audit Logging**: All queries, document access, and external API calls logged

## Privacy Architecture

- **Default**: All processing self-hosted (LLM, embeddings, re-ranking)
- **External APIs**: Optional, require explicit opt-in, fully audited
- **Telemetry**: Disabled by default
- **Data Flow**: Documented and visible in privacy dashboard

## Scalability

- **Vector Search**: HNSW indexes for fast similarity search
- **LLM**: vLLM for high concurrency (recommended for >10 users)
- **Database**: Connection pooling, query optimization
- **Caching**: Query result caching for frequently asked questions
