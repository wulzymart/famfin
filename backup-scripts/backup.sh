#!/bin/bash
# Daily backup script for FamFin SQLite database
# Runs at 2:00 AM daily via cron
# Backups are encrypted with AES-256 via openssl

set -euo pipefail

BACKUP_DIR="/data/backups"
DB_FILE="/data/famfin.db"
DATE=$(date +%Y-%m-%d)
RETENTION_DAYS=30
ENCRYPTION_KEY="${ENCRYPTION_KEY:-}"

mkdir -p "$BACKUP_DIR"

if [ -f "$DB_FILE" ]; then
    if [ -n "$ENCRYPTION_KEY" ]; then
        # Encrypt backup with AES-256-CBC
        openssl enc -aes-256-cbc -salt -pbkdf2 \
            -in "$DB_FILE" \
            -out "$BACKUP_DIR/famfin-${DATE}.db.enc" \
            -pass pass:"$ENCRYPTION_KEY"
        gzip "$BACKUP_DIR/famfin-${DATE}.db.enc"
        echo "[$(date)] Encrypted backup created: famfin-${DATE}.db.enc.gz"
    else
        # Unencrypted fallback (log warning)
        echo "[$(date)] WARNING: ENCRYPTION_KEY not set. Creating unencrypted backup."
        cp "$DB_FILE" "$BACKUP_DIR/famfin-${DATE}.db"
        gzip "$BACKUP_DIR/famfin-${DATE}.db"
        echo "[$(date)] Backup created (UNENCRYPTED): famfin-${DATE}.db.gz"
    fi
else
    echo "[$(date)] WARNING: Database file not found at $DB_FILE"
    exit 1
fi

# Remove backups older than retention period
find "$BACKUP_DIR" -name "famfin-*.db.*.gz" -mtime "+${RETENTION_DAYS}" -delete

echo "[$(date)] Backup complete. Retention: ${RETENTION_DAYS} days"
