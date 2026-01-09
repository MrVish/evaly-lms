#!/bin/bash

# Database migration script for LMS
# Usage: ./migrate-database.sh [command]
# Commands: upgrade, downgrade, current, history

set -e

# Configuration
BACKEND_DIR="${BACKEND_DIR:-./backend}"
DATABASE_URL="${DATABASE_URL:-sqlite:///./data/lms.db}"

# Change to backend directory
cd "$BACKEND_DIR"

# Set environment variables
export DATABASE_URL="$DATABASE_URL"
export PYTHONPATH="$PWD"

COMMAND="${1:-upgrade}"

echo "Running database migration: $COMMAND"
echo "Database URL: $DATABASE_URL"

case "$COMMAND" in
    "upgrade")
        echo "Upgrading database to latest version..."
        alembic upgrade head
        ;;
    "downgrade")
        if [ -z "$2" ]; then
            echo "Usage: $0 downgrade <revision>"
            echo "Use 'history' command to see available revisions"
            exit 1
        fi
        echo "Downgrading database to revision: $2"
        alembic downgrade "$2"
        ;;
    "current")
        echo "Current database revision:"
        alembic current
        ;;
    "history")
        echo "Migration history:"
        alembic history --verbose
        ;;
    "stamp")
        if [ -z "$2" ]; then
            echo "Usage: $0 stamp <revision>"
            exit 1
        fi
        echo "Stamping database with revision: $2"
        alembic stamp "$2"
        ;;
    "revision")
        if [ -z "$2" ]; then
            echo "Usage: $0 revision <message>"
            exit 1
        fi
        echo "Creating new migration: $2"
        alembic revision --autogenerate -m "$2"
        ;;
    *)
        echo "Unknown command: $COMMAND"
        echo "Available commands: upgrade, downgrade, current, history, stamp, revision"
        exit 1
        ;;
esac

echo "Migration command completed"