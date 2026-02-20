# API Reference

## Authentication

### Google OAuth2 Flow

1. **Get Authorization URL**
   ```
   GET /api/auth/google
   Response: { "authorization_url": "https://..." }
   ```

2. **OAuth Callback**
   ```
   GET /api/auth/google/callback?code=...
   Response: { "access_token": "...", "token_type": "bearer" }
   ```

3. **Get Current User**
   ```
   GET /api/auth/me
   Headers: Authorization: Bearer <token>
   Response: { "id": 1, "email": "...", "name": "...", "role": "user" }
   ```

## Documents

### Upload Document
```
POST /api/documents/upload
Headers: Authorization: Bearer <token>
Content-Type: multipart/form-data
Body:
  - file: <file>
  - title: string (optional)
  - document_type: string
  - matter_number: string (optional)
Response: Document object
```

### List Documents
```
GET /api/documents/?skip=0&limit=100
Headers: Authorization: Bearer <token>
Response: [Document, ...]
```

### Get Document
```
GET /api/documents/{document_id}
Headers: Authorization: Bearer <token>
Response: Document object
```

### Delete Document
```
DELETE /api/documents/{document_id}
Headers: Authorization: Bearer <token>
Response: { "message": "Document deleted successfully" }
```

## Queries

### Query RAG System
```
POST /api/queries/
Headers: Authorization: Bearer <token>
Body: { "query": "your question", "top_k": 10 }
Response: {
  "answer": "...",
  "citations": [...],
  "confidence": 0.85,
  "sources_found": true
}
```

## Admin

### List Users (Admin Only)
```
GET /api/admin/users?skip=0&limit=100
Headers: Authorization: Bearer <token>
Response: [User, ...]
```

### Get Query Logs (Admin Only)
```
GET /api/admin/audit/queries?skip=0&limit=100
Headers: Authorization: Bearer <token>
Response: [QueryLog, ...]
```

### Get Privacy Status (Admin Only)
```
GET /api/admin/privacy/status
Headers: Authorization: Bearer <token>
Response: {
  "privacy_mode": "standard",
  "block_outbound_connections": false,
  ...
}
```

## Error Responses

All errors follow this format:
```json
{
  "detail": "Error message"
}
```

Common status codes:
- `400`: Bad Request (invalid input)
- `401`: Unauthorized (missing/invalid token)
- `403`: Forbidden (insufficient permissions)
- `404`: Not Found
- `429`: Rate Limit Exceeded
- `500`: Internal Server Error
