# Privacy Guarantees

## Privacy Modes

### Strict Mode (`PRIVACY_MODE=strict`)

- ✅ All processing is self-hosted
- ✅ No external API calls allowed
- ✅ Network isolation enforced
- ✅ All telemetry disabled
- ✅ Google Drive sync disabled
- ✅ Air-gapped deployment ready

### Standard Mode (`PRIVACY_MODE=standard`, default)

- ✅ Self-hosted by default
- ✅ External APIs require explicit opt-in
- ✅ External API usage logged and audited
- ✅ Privacy warnings shown
- ✅ Telemetry disabled by default

### Permissive Mode (`PRIVACY_MODE=permissive`)

- ⚠️ Allows external APIs with warnings
- ⚠️ All external API calls logged
- ⚠️ User consent required

## Data Flow Guarantees

### What Stays Local (Default)

- ✅ All document content
- ✅ All embeddings (generated locally)
- ✅ All LLM inference (self-hosted)
- ✅ All re-ranking (local models)
- ✅ All user queries and responses
- ✅ All audit logs

### What Goes External (Only if Enabled)

- ⚠️ Google OAuth: Authentication only (no document content)
- ⚠️ Google Drive Sync: Documents synced from Drive
- ⚠️ OpenAI API: Document chunks and queries (if opt-in)
- ⚠️ Cohere API: Query-chunk pairs (if opt-in)

## Audit Logging

All external API calls are logged with:
- Timestamp
- User ID
- API provider
- Endpoint
- Data summary (not full content)
- Response status

View audit logs in Admin Panel → Privacy Dashboard.

## Compliance

- **GDPR**: Right to deletion, data portability
- **HIPAA**: Encryption, access controls, audit logs
- **SOC 2**: Security controls, monitoring, logging

## Air-Gapped Deployment

For maximum privacy, deploy in air-gapped mode:

1. Pre-download all models
2. Set `BLOCK_OUTBOUND_CONNECTIONS=true`
3. Set `PRIVACY_MODE=strict`
4. Use local authentication (no Google OAuth)

See [AIR_GAPPED_DEPLOYMENT.md](AIR_GAPPED_DEPLOYMENT.md) for complete guide.
