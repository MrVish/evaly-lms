#!/bin/bash

# Database restore script for LMS
# Usage: ./restore-database.sh <backup-file>

set -e

# Configuration
DATABASE_PATH="${DATABASE_PATH:-./data/lms.db}"

if [ -z "$1" ]; then
    echo "Usage: $0 <backup-file>"
    echo "Available backups:"
    ls -la ./backups/lms-backup-*.db 2>/dev/null || echo "No backups found"
    exit 1
fi

BACKUP_FILE="$1"

echo "Starting database restore..."
echo "Backup file: $BACKUP_FILE"
echo "Target: $DATABASE_PATH"

# Check if backup file exists
if [ ! -f "$BACKUP_FILE" ]; then
    echo "Error: Backup file not found at $BACKUP_FILE"
    exit 1
fi

# Verify backup integrity before restore
echo "Verifying backup integrity..."
sqlite3 "$BACKUP_FILE" "PRAGMA integrity_check;" > /dev/null
echo "Backup integrity verified"

# Create backup of current database if it exists
if [ -f "$DATABASE_PATH" ]; then
    CURRENT_BACKUP="$DATABASE_PATH.pre-restore-$(date +%Y%m%d-%H%M%S)"
    echo "Creating backup of current database: $CURRENT_BACKUP"
    cp "$DATABASE_PATH" "$CURRENT_BACKUP"
fi

# Ensure target directory exists
mkdir -p "$(dirname "$DATABASE_PATH")"

# Restore database
echo "Restoring database..."
cp "$BACKUP_FILE" "$DATABASE_PATH"

# Verify restored database
echo "Verifying restored database..."
sqlite3 "$DATABASE_PATH" "PRAGMA integrity_check;" > /dev/null

echo "Database restore completed successfully"
echo "Note: If you have a running application, restart it to use the restored database"