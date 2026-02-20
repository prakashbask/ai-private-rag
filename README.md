# Private Legal RAG System

A secure, self-hosted RAG (Retrieval-Augmented Generation) system for legal documents with mandatory source citations, Google Workspace SSO, and comprehensive privacy controls.

## Features

- **Secure & Private**: Self-hosted by default with optional external API support
- **Accurate Citations**: Every answer references specific documents, page numbers, and sections
- **No Hallucinations**: Strict source validation and confidence thresholds
- **Legal Domain Optimized**: Summary-Augmented Chunking (SAC) and legal-domain embeddings
- **Hybrid Search**: Combines vector similarity, metadata filters, and full-text search
- **Self-Hosted LLM**: Supports Ollama/vLLM with legal-domain models (SaulLM-7B, Llama 3.1 8B)
- **Privacy Controls**: Network isolation, telemetry blocking, external API audit logging
- **Google Workspace SSO**: OAuth2 authentication with workspace domain restriction

## Architecture

- **Backend**: FastAPI (Python 3.11+)
- **Vector DB**: PostgreSQL 15+ with pgvector extension
- **Embeddings**: Legal-domain sentence-transformers (default) or OpenAI (opt-in)
- **Re-ranking**: Cross-encoder models (default) or Cohere API (opt-in)
- **LLM**: Self-hosted via Ollama/vLLM (default) or OpenAI (opt-in)
- **Frontend**: React 18+ with TypeScript

## Quick Start

See [docs/INSTALLATION.md](docs/INSTALLATION.md) for detailed setup instructions.

```bash
# Clone and setup
git clone <repository>
cd ai-private-rag

# Configure environment
cp .env.example .env
# Edit .env with your configuration

# Start services
docker-compose up -d
```

## Privacy Modes

- **Strict**: All self-hosted, no external APIs
- **Standard** (default): Self-hosted default, external APIs require opt-in
- **Permissive**: External APIs allowed with warnings

## Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [Next Steps - Deployment Guide](docs/NEXT_STEPS.md) ⭐ **Start Here**
- [Architecture Overview](docs/ARCHITECTURE.md)
- [Privacy Guarantees](docs/PRIVACY_GUARANTEES.md)
- [User Manual](docs/USER_MANUAL.md)
- [API Reference](docs/API_REFERENCE.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)

## License

Proprietary - Internal use only
