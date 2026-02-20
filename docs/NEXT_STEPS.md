# Next Steps - Deployment and Setup Guide

## Overview

This document outlines the steps to deploy and configure the Private Legal RAG System after the initial implementation is complete.

## Prerequisites Checklist

Before starting deployment, ensure you have:

- [ ] Docker and Docker Compose installed
- [ ] At least 16GB RAM (32GB+ recommended for LLM)
- [ ] NVIDIA GPU with 16GB+ VRAM (optional but recommended)
- [ ] 50GB+ free disk space
- [ ] Network access for initial setup (if not air-gapped)
- [ ] Google OAuth2 credentials (if using Google authentication)
- [ ] Domain name and SSL certificates (for production)

## Step 1: Environment Configuration

### 1.1 Copy Environment Files

```bash
cd /path/to/ai-private-rag
cp backend/.env.example backend/.env
cp frontend/.env.example frontend/.env
```

### 1.2 Configure Backend Environment

Edit `backend/.env` with your settings:

**Required Settings:**
```env
# Database
DATABASE_URL=postgresql://legalrag_user:CHANGE_THIS_PASSWORD@postgres:5432/legalrag_db

# JWT Secret (CRITICAL: Change this!)
JWT_SECRET_KEY=generate-a-strong-random-secret-key-here

# Google OAuth (if using)
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GOOGLE_WORKSPACE_DOMAIN=yourcompany.com
GOOGLE_REDIRECT_URI=http://your-domain.com/auth/google/callback
```

**Privacy Configuration:**
```env
# Set privacy mode
PRIVACY_MODE=standard  # Options: strict, standard, permissive

# For maximum privacy (air-gapped)
BLOCK_OUTBOUND_CONNECTIONS=false  # Set to true for air-gapped
DISABLE_TELEMETRY=true
```

**LLM Configuration:**
```env
# Default: Self-hosted Ollama
LLM_PROVIDER=ollama
LLM_BASE_URL=http://ollama:11434
LLM_MODEL_NAME=saullm-7b

# Or use vLLM for production
# LLM_PROVIDER=vllm
# LLM_BASE_URL=http://vllm:8000/v1
```

### 1.3 Configure Frontend Environment

Edit `frontend/.env`:

```env
VITE_API_BASE_URL=http://localhost:8000  # Change for production
VITE_GOOGLE_CLIENT_ID=your-google-client-id
VITE_ENABLE_GOOGLE_AUTH=true
```

## Step 2: Initial Deployment

### 2.1 Start Infrastructure Services

```bash
# Start PostgreSQL and Ollama
docker-compose up -d postgres ollama

# Wait for services to be healthy (check logs)
docker-compose logs -f postgres
docker-compose logs -f ollama
```

### 2.2 Initialize Database

The database schema will be automatically created on first startup. Verify:

```bash
docker exec legal_rag_postgres psql -U legalrag_user -d legalrag_db -c "\dt"
```

You should see tables: `users`, `documents`, `document_chunks`, `query_logs`, etc.

### 2.3 Download LLM Model

```bash
# Pull legal-domain model (this may take 10-30 minutes)
docker exec legal_rag_ollama ollama pull saullm-7b

# Or use alternative models:
# docker exec legal_rag_ollama ollama pull llama3.1:8b
# docker exec legal_rag_ollama ollama pull mistral:7b

# Verify model is available
docker exec legal_rag_ollama ollama list
```

### 2.4 Start All Services

```bash
# Start backend and frontend
docker-compose up -d

# Check all services are running
docker-compose ps
```

### 2.5 Verify Services

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Ollama**: http://localhost:11434

## Step 3: Initial Setup Tasks

### 3.1 Create Admin User

**Option A: Via Database (if not using Google OAuth)**

```bash
docker exec -it legal_rag_postgres psql -U legalrag_user -d legalrag_db

INSERT INTO users (email, name, role, is_active) 
VALUES ('admin@yourcompany.com', 'Admin User', 'admin', true);
```

**Option B: Via Google OAuth**

1. Navigate to http://localhost:3000/login
2. Sign in with Google account
3. First user is automatically created as regular user
4. Manually promote to admin via database:

```sql
UPDATE users SET role = 'admin' WHERE email = 'admin@yourcompany.com';
```

### 3.2 Configure Google OAuth2 (if using)

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create OAuth 2.0 credentials
3. Add authorized redirect URI: `http://your-domain.com/auth/google/callback`
4. Copy Client ID and Secret to `backend/.env`
5. Restart backend: `docker-compose restart backend`

### 3.3 Test Document Upload

1. Log in to the application
2. Navigate to "Upload" page
3. Upload a test PDF or DOCX document
4. Wait for processing (check backend logs)
5. Verify document appears in "Documents" page

### 3.4 Test Query System

1. Navigate to "Query" page
2. Enter a test question about uploaded document
3. Verify answer includes citations
4. Check citations link to correct document and page

## Step 4: Production Deployment

### 4.1 Security Hardening

**Update Secrets:**
```bash
# Generate strong JWT secret
openssl rand -hex 32

# Update in backend/.env
JWT_SECRET_KEY=<generated-secret>
```

**Configure HTTPS:**
- Set up reverse proxy (nginx/traefik) with SSL certificates
- Update `ALLOWED_ORIGINS` in backend/.env
- Update frontend API URL to use HTTPS

**File Permissions:**
```bash
# Ensure document storage has restricted permissions
docker exec legal_rag_backend chmod 700 /data/documents
docker exec legal_rag_backend chown -R app:app /data/documents
```

### 4.2 Production Environment Variables

Update `backend/.env` for production:

```env
ENVIRONMENT=production
DEBUG=false
PRIVACY_MODE=strict  # For maximum privacy
BLOCK_OUTBOUND_CONNECTIONS=true  # If air-gapped
ALLOWED_ORIGINS=https://your-domain.com
```

### 4.3 Resource Optimization

**For Production Scale:**

1. **Use vLLM instead of Ollama** (better for >10 concurrent users):
   ```yaml
   # In docker-compose.yml, replace ollama service with vllm
   ```

2. **Optimize Database:**
   ```sql
   -- Increase connection pool
   -- Configure shared_buffers and work_mem
   ```

3. **Enable Query Caching:**
   - Configure Redis for query result caching (optional)

### 4.4 Backup Configuration

Set up automated backups:

```bash
# Add to crontab
0 2 * * * /path/to/scripts/backup/backup.sh

# Or use Docker cron
# See scripts/backup/backup.sh for details
```

## Step 5: User Onboarding

### 5.1 Create User Accounts

**Via Google OAuth:**
- Users sign in automatically with Google Workspace accounts
- Domain restriction ensures only authorized users

**Via Manual Creation:**
```sql
INSERT INTO users (email, name, role, is_active) 
VALUES ('user@yourcompany.com', 'User Name', 'user', true);
```

### 5.2 User Training

Provide users with:
1. Access to [User Manual](USER_MANUAL.md)
2. Training session on:
   - Document upload process
   - Query interface usage
   - Understanding citations
   - Best practices for queries

### 5.3 Document Migration

**Bulk Upload Process:**

1. Prepare documents in organized folders
2. Use batch upload script (to be created) or manual upload
3. Verify all documents are indexed
4. Test queries against migrated documents

## Step 6: Monitoring and Maintenance

### 6.1 Health Checks

Set up monitoring for:
- Service health (Docker containers)
- Database performance
- LLM response times
- Disk space usage
- Query success rates

### 6.2 Regular Maintenance Tasks

**Daily:**
- Check service logs for errors
- Monitor disk space
- Review audit logs for anomalies

**Weekly:**
- Review query logs for patterns
- Check backup completion
- Update document index if needed

**Monthly:**
- Review and clean up old audit logs
- Optimize database indexes
- Update LLM models if needed
- Review privacy dashboard

### 6.3 Backup Verification

```bash
# Test restore process
./scripts/backup/restore.sh /backups/legal_rag_backup_YYYYMMDD_HHMMSS

# Verify data integrity
```

## Step 7: Troubleshooting Common Issues

### Issue: Services Won't Start

**Check:**
```bash
# View logs
docker-compose logs backend
docker-compose logs postgres
docker-compose logs ollama

# Check port conflicts
netstat -tulpn | grep -E '3000|8000|5432|11434'
```

### Issue: LLM Not Responding

**Solutions:**
1. Verify model is downloaded: `docker exec legal_rag_ollama ollama list`
2. Check LLM logs: `docker-compose logs ollama`
3. Verify LLM_BASE_URL in backend/.env matches container name
4. Test LLM directly: `curl http://localhost:11434/api/generate`

### Issue: Documents Not Indexing

**Check:**
1. Backend logs for parsing errors
2. Database for document_chunks entries
3. File storage permissions
4. Embedding model availability

### Issue: Queries Return No Results

**Solutions:**
1. Lower confidence threshold temporarily
2. Check if documents are indexed (query document_chunks table)
3. Verify pgvector indexes are created
4. Try different query phrasing

## Step 8: Advanced Configuration

### 8.1 Fine-Tune LLM (Optional)

For better accuracy on your specific legal domain:

1. Prepare training data (3,000-10,000 Q&A pairs)
2. Use LoRA fine-tuning with Unsloth or PEFT
3. Deploy fine-tuned model to Ollama/vLLM
4. Update LLM_MODEL_NAME in configuration

### 8.2 Custom Embeddings (Optional)

For legal-domain specific embeddings:

1. Fine-tune sentence-transformers model on legal corpus
2. Update EMBEDDING_MODEL_NAME in configuration
3. Re-index all documents

### 8.3 S3-Compatible Storage (Optional)

For scalable file storage:

1. Configure MinIO or AWS S3 credentials
2. Update storage service to use S3 backend
3. Migrate existing documents

## Step 9: Security Audit

Before going live:

- [ ] All default passwords changed
- [ ] JWT secret is strong and unique
- [ ] HTTPS configured
- [ ] Firewall rules configured
- [ ] Rate limiting enabled
- [ ] Input validation tested
- [ ] Privacy mode configured appropriately
- [ ] Audit logging verified
- [ ] Backup system tested
- [ ] Access controls verified

## Step 10: Go-Live Checklist

- [ ] All services running and healthy
- [ ] Database backups configured
- [ ] SSL certificates installed
- [ ] User accounts created
- [ ] Initial documents uploaded and indexed
- [ ] Test queries successful
- [ ] Monitoring configured
- [ ] Documentation provided to users
- [ ] Support process established

## Post-Deployment

### Immediate Actions (First Week)

1. Monitor system performance closely
2. Gather user feedback
3. Address any urgent issues
4. Fine-tune configuration based on usage patterns

### Ongoing Improvements

1. Collect query patterns for optimization
2. Update document corpus regularly
3. Fine-tune models based on feedback
4. Add new features based on user needs
5. Regular security updates

## Support and Resources

- **Documentation**: See `docs/` directory
- **Troubleshooting**: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- **API Reference**: [API_REFERENCE.md](API_REFERENCE.md)
- **Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md)

## Next Phase Enhancements (Future)

Consider implementing:

1. **Advanced Features:**
   - Multi-language support
   - Document versioning
   - Collaborative annotations
   - Export functionality

2. **Performance:**
   - Query result caching (Redis)
   - CDN for static assets
   - Database read replicas
   - Load balancing

3. **Integration:**
   - Slack/Teams notifications
   - Email alerts
   - Calendar integration
   - Case management system integration

4. **Analytics:**
   - Usage dashboards
   - Query analytics
   - Document access patterns
   - Performance metrics

---

**Last Updated**: 2025-02-20
**Version**: 1.0.0
