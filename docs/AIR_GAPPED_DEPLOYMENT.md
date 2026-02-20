# Air-Gapped Deployment Guide

## Overview

Air-gapped deployment ensures complete network isolation - no external connections are made.

## Prerequisites

1. Pre-download all required models
2. Configure local authentication (no Google OAuth)
3. Disable all external API integrations

## Model Downloads

### Embedding Models

```bash
# Download sentence-transformers model
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-mpnet-base-v2')"
```

### LLM Models

**For Ollama:**
```bash
# On internet-connected machine
docker run -v ollama_data:/root/.ollama ollama/ollama ollama pull saullm-7b

# Copy volume to air-gapped machine
docker save ollama/ollama > ollama-image.tar
# Transfer and load on air-gapped machine
docker load < ollama-image.tar
```

**For vLLM:**
```bash
# Download model weights from HuggingFace
# Transfer to air-gapped machine
# Configure vLLM to use local model path
```

### Re-ranking Models

```bash
# Download cross-encoder model
python -c "from sentence_transformers import CrossEncoder; CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')"
```

## Configuration

### Environment Variables

```env
PRIVACY_MODE=strict
BLOCK_OUTBOUND_CONNECTIONS=true
USE_OPENAI_EMBEDDINGS=false
USE_OPENAI_LLM=false
USE_COHERE_RERANK=false
ENABLE_GOOGLE_DRIVE_SYNC=false
DISABLE_TELEMETRY=true
```

### Docker Compose

Set network to internal:
```yaml
networks:
  legal_rag_network:
    driver: bridge
    internal: true  # Block outbound connections
```

### Local Authentication

Configure local user management instead of Google OAuth:
- Create users directly in database
- Use JWT tokens for authentication
- No external authentication providers

## Verification

1. Check privacy status: Admin Panel → Privacy Dashboard
2. Verify no external API calls in audit logs
3. Test network isolation: Attempt external connection (should fail)
4. Confirm all models load from local storage

## Maintenance

- Updates must be done offline
- Model updates require manual transfer
- Backup/restore done via local storage only
