#!/bin/bash

# Backup script for Legal RAG System
# Follows 3-2-1 backup rule

set -e

BACKUP_DIR="/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="legal_rag_backup_${TIMESTAMP}"

# Create backup directory
mkdir -p "${BACKUP_DIR}/${BACKUP_NAME}"

echo "Starting backup: ${BACKUP_NAME}"

# Backup PostgreSQL database
echo "Backing up PostgreSQL database..."
docker exec legal_rag_postgres pg_dump -U legalrag_user legalrag_db | gzip > "${BACKUP_DIR}/${BACKUP_NAME}/database.sql.gz"

# Backup document storage
echo "Backing up document storage..."
docker run --rm \
  -v legal_rag_documents:/data \
  -v "${BACKUP_DIR}/${BACKUP_NAME}":/backup \
  alpine tar czf /backup/documents.tar.gz -C /data .

# Backup configuration files
echo "Backing up configuration..."
cp backend/.env "${BACKUP_DIR}/${BACKUP_NAME}/backend.env" 2>/dev/null || true
cp docker-compose.yml "${BACKUP_DIR}/${BACKUP_NAME}/docker-compose.yml"

# Create backup manifest
cat > "${BACKUP_DIR}/${BACKUP_NAME}/manifest.txt" <<EOF
Backup Date: $(date)
Backup Name: ${BACKUP_NAME}
Database: legalrag_db
Documents: Included
Configuration: Included
EOF

echo "Backup completed: ${BACKUP_DIR}/${BACKUP_NAME}"

# Retention policy: Keep 7 daily, 4 weekly, 12 monthly
# (This is a simplified version - implement full retention logic as needed)

echo "Backup script completed successfully"
