# Deployment Checklist

Use this checklist to track your deployment progress.

## Pre-Deployment

- [ ] Docker and Docker Compose installed
- [ ] System requirements met (16GB+ RAM, 50GB+ disk space)
- [ ] Network access configured (or air-gapped setup prepared)
- [ ] Google OAuth2 credentials obtained (if using)
- [ ] SSL certificates obtained (for production)

## Configuration

- [ ] `backend/.env` file created from `.env.example`
- [ ] `frontend/.env` file created from `.env.example`
- [ ] Database password changed from default
- [ ] JWT secret key generated and set
- [ ] Google OAuth credentials configured (if using)
- [ ] Privacy mode selected (strict/standard/permissive)
- [ ] LLM provider selected (ollama/vllm)
- [ ] API base URLs configured correctly

## Initial Deployment

- [ ] PostgreSQL container started and healthy
- [ ] Ollama/vLLM container started and healthy
- [ ] Database schema initialized successfully
- [ ] LLM model downloaded (`ollama pull saullm-7b`)
- [ ] Backend container started and healthy
- [ ] Frontend container started and healthy
- [ ] All services accessible via browser/API

## Initial Setup

- [ ] Admin user created (via OAuth or database)
- [ ] Test document uploaded successfully
- [ ] Document indexed (chunks created in database)
- [ ] Test query executed successfully
- [ ] Citations displayed correctly
- [ ] Audit logs recording properly

## Production Hardening

- [ ] Strong JWT secret configured
- [ ] HTTPS/SSL configured
- [ ] File permissions set correctly
- [ ] Rate limiting enabled
- [ ] Input validation tested
- [ ] Security middleware active
- [ ] Privacy mode configured appropriately
- [ ] Outbound connections blocked (if air-gapped)

## Backup & Monitoring

- [ ] Backup script configured
- [ ] Backup schedule set (cron job)
- [ ] Backup restore tested
- [ ] Monitoring configured
- [ ] Log aggregation set up
- [ ] Alerting configured

## User Onboarding

- [ ] User accounts created
- [ ] User training materials prepared
- [ ] User manual provided
- [ ] Initial documents migrated
- [ ] Support process established

## Security Audit

- [ ] Default passwords changed
- [ ] Secrets rotated
- [ ] Firewall rules configured
- [ ] Access controls verified
- [ ] Audit logging verified
- [ ] Privacy dashboard reviewed

## Go-Live

- [ ] All services running
- [ ] Database backups working
- [ ] Test queries successful
- [ ] Users can log in
- [ ] Documents can be uploaded
- [ ] Queries return accurate results
- [ ] Citations working correctly
- [ ] Performance acceptable (<10s response time)

## Post-Deployment (First Week)

- [ ] System performance monitored
- [ ] User feedback collected
- [ ] Issues addressed
- [ ] Configuration tuned
- [ ] Documentation updated

## Sign-Off

- [ ] Technical lead approval: ________________
- [ ] Security review: ________________
- [ ] User acceptance: ________________
- [ ] Date: ________________

---

**Notes:**
- Check off items as you complete them
- Add notes for any issues encountered
- Update this checklist based on your specific deployment needs
