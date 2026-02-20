# Installation Guide

## Prerequisites

- Docker and Docker Compose installed
- At least 16GB RAM (32GB recommended for LLM)
- NVIDIA GPU with 16GB+ VRAM (optional but recommended for LLM)
- 50GB+ free disk space

## Quick Start

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-private-rag
   ```

2. **Configure environment variables**
   ```bash
   cp backend/.env.example backend/.env
   # Edit backend/.env with your configuration
   ```

3. **Start services**
   ```bash
   docker-compose up -d
   ```

4. **Initialize Ollama with legal model** (if using Ollama)
   ```bash
   docker exec -it legal_rag_ollama ollama pull saullm-7b
   # Or use: ollama pull llama3.1:8b
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Configuration

### Required Environment Variables

Edit `backend/.env`:

- `DATABASE_URL`: PostgreSQL connection string
- `JWT_SECRET_KEY`: Secret key for JWT tokens (change in production!)
- `GOOGLE_CLIENT_ID`: Google OAuth2 client ID (if using Google auth)
- `GOOGLE_CLIENT_SECRET`: Google OAuth2 client secret
- `GOOGLE_WORKSPACE_DOMAIN`: Your workspace domain (e.g., "yourcompany.com")

### Privacy Configuration

- `PRIVACY_MODE`: Set to "strict" for maximum privacy (no external APIs)
- `BLOCK_OUTBOUND_CONNECTIONS`: Set to true for air-gapped deployment
- `USE_OPENAI_EMBEDDINGS`: Set to true only if you want to use OpenAI (requires opt-in)
- `USE_OPENAI_LLM`: Set to true only if you want to use OpenAI LLM (requires opt-in)

### LLM Configuration

- `LLM_PROVIDER`: "ollama" (default) or "vllm"
- `LLM_MODEL_NAME`: Model name (e.g., "saullm-7b", "llama3.1:8b")
- `LLM_BASE_URL`: LLM service URL (default: "http://ollama:11434")

## Production Deployment

1. **Set strong secrets**: Update `JWT_SECRET_KEY` and all API keys
2. **Configure HTTPS**: Set up reverse proxy (nginx/traefik) with SSL certificates
3. **Enable strict privacy mode**: Set `PRIVACY_MODE=strict` for maximum security
4. **Configure backups**: Set up automated backups (see `scripts/backup/`)
5. **Monitor resources**: Ensure sufficient RAM/VRAM for LLM inference

## Troubleshooting

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for common issues and solutions.
