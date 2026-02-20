#!/bin/bash

# Restore script for Legal RAG System

set -e

if [ -z "$1" ]; then
    echo "Usage: $0 <backup_directory>"
    exit 1
fi

BACKUP_DIR="$1"

if [ ! -d "$BACKUP_DIR" ]; then
    echo "Error: Backup directory not found: $BACKUP_DIR"
    exit 1
fi

echo "Starting restore from: $BACKUP_DIR"

# Restore PostgreSQL database
if [ -f "${BACKUP_DIR}/database.sql.gz" ]; then
    echo "Restoring PostgreSQL database..."
    gunzip -c "${BACKUP_DIR}/database.sql.gz" | docker exec -i legal_rag_postgres psql -U legalrag_user legalrag_db
fi

# Restore document storage
if [ -f "${BACKUP_DIR}/documents.tar.gz" ]; then
    echo "Restoring document storage..."
    docker run --rm \
      -v legal_rag_documents:/data \
      -v "${BACKUP_DIR}":/backup \
      alpine sh -c "cd /data && rm -rf * && tar xzf /backup/documents.tar.gz"
fi

# Restore configuration (manual step - user should review)
if [ -f "${BACKUP_DIR}/backend.env" ]; then
    echo "Configuration file found. Please review and restore manually:"
    echo "  ${BACKUP_DIR}/backend.env"
fi

echo "Restore completed. Please restart services: docker-compose restart"
