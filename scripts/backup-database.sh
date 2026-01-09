#!/bin/bash

# Database backup script for LMS
# Usage: ./backup-database.sh [backup-name]

set -e

# Configuration
BACKUP_DIR="${BACKUP_DIR:-./backups}"
DATABASE_PATH="${DATABASE_PATH:-./data/lms.db}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

# Generate backup filename
if [ -n "$1" ]; then
    BACKUP_NAME="$1"
else
    BACKUP_NAME="lms-backup-$(date +%Y%m%d-%H%M%S)"
fi

BACKUP_FILE="$BACKUP_DIR/$BACKUP_NAME.db"

echo "Starting database backup..."
echo "Source: $DATABASE_PATH"
echo "Destination: $BACKUP_FILE"

# Check if source database exists
if [ ! -f "$DATABASE_PATH" ]; then
    echo "Error: Database file not found at $DATABASE_PATH"
    exit 1
fi

# Create backup using SQLite backup command
sqlite3 "$DATABASE_PATH" ".backup '$BACKUP_FILE'"

# Verify backup
if [ -f "$BACKUP_FILE" ]; then
    BACKUP_SIZE=$(stat -f%z "$BACKUP_FILE" 2>/dev/null || stat -c%s "$BACKUP_FILE" 2>/dev/null)
    echo "Backup completed successfully: $BACKUP_FILE ($BACKUP_SIZE bytes)"
    
    # Test backup integrity
    sqlite3 "$BACKUP_FILE" "PRAGMA integrity_check;" > /dev/null
    echo "Backup integrity verified"
else
    echo "Error: Backup failed"
    exit 1
fi

# Cleanup old backups
echo "Cleaning up backups older than $RETENTION_DAYS days..."
find "$BACKUP_DIR" -name "lms-backup-*.db" -type f -mtime +$RETENTION_DAYS -delete

echo "Backup process completed"