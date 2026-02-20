# Troubleshooting Guide

## Common Issues

### Database Connection Errors

**Problem**: Backend cannot connect to PostgreSQL

**Solutions**:
1. Check PostgreSQL container is running: `docker ps`
2. Verify `DATABASE_URL` in `.env` matches docker-compose.yml
3. Check database logs: `docker logs legal_rag_postgres`
4. Ensure pgvector extension is installed

### LLM Not Responding

**Problem**: Queries fail with LLM errors

**Solutions**:
1. Check Ollama/vLLM container is running: `docker ps`
2. Verify model is downloaded: `docker exec legal_rag_ollama ollama list`
3. Check LLM logs: `docker logs legal_rag_ollama`
4. Verify `LLM_BASE_URL` in `.env` matches container name
5. For vLLM, ensure GPU is available if configured

### Embedding Generation Fails

**Problem**: Document upload fails during embedding generation

**Solutions**:
1. Check embedding model is downloaded (first upload may take time)
2. Verify sufficient disk space for model cache
3. Check logs for specific error: `docker logs legal_rag_backend`
4. If using OpenAI, verify API key is set and valid

### Vector Search Returns No Results

**Problem**: Queries return "No matching precedent/document found"

**Solutions**:
1. Verify documents are indexed: Check document_chunks table
2. Check confidence threshold: Lower `RETRIEVAL_CONFIDENCE_THRESHOLD` if needed
3. Verify pgvector indexes are created: Check database schema
4. Try different query phrasing

### Google OAuth Not Working

**Problem**: Cannot sign in with Google

**Solutions**:
1. Verify `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are set
2. Check redirect URI matches Google OAuth configuration
3. Verify workspace domain restriction (if configured)
4. Check browser console for errors

### Frontend Cannot Connect to Backend

**Problem**: Frontend shows connection errors

**Solutions**:
1. Verify backend is running: `docker ps`
2. Check `VITE_API_BASE_URL` in frontend `.env`
3. Verify CORS settings in backend
4. Check network connectivity between containers

## Performance Issues

### Slow Query Responses

1. Increase `PGVECTOR_HNSW_EF_SEARCH` for better recall (slower)
2. Reduce `RETRIEVAL_TOP_K` for faster retrieval
3. Use vLLM instead of Ollama for better throughput
4. Enable query caching

### Slow Document Processing

1. Reduce chunk size for faster embedding generation
2. Use batch processing for multiple documents
3. Consider GPU acceleration for embeddings

## Logs

### View Backend Logs
```bash
docker logs legal_rag_backend
docker logs -f legal_rag_backend  # Follow logs
```

### View Database Logs
```bash
docker logs legal_rag_postgres
```

### View LLM Logs
```bash
docker logs legal_rag_ollama
# or
docker logs legal_rag_vllm
```

## Getting Help

1. Check logs for specific error messages
2. Verify configuration matches documentation
3. Check system resources (RAM, disk space)
4. Review privacy mode settings
