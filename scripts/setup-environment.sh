#!/bin/bash

# Environment setup script for LMS
# Usage: ./setup-environment.sh [environment]
# Environments: development, staging, production

set -e

ENVIRONMENT="${1:-development}"

echo "Setting up LMS environment: $ENVIRONMENT"

# Create necessary directories
echo "Creating directories..."
mkdir -p data logs backups ssl

# Copy appropriate environment file
case "$ENVIRONMENT" in
    "development")
        if [ ! -f ".env" ]; then
            echo "Creating development .env file..."
            cp .env.example .env
            echo "Please edit .env file with your configuration"
        else
            echo ".env file already exists"
        fi
        ;;
    "production")
        if [ ! -f ".env" ]; then
            echo "Creating production .env file..."
            cp .env.production .env
            echo "IMPORTANT: Edit .env file with secure production values!"
            echo "- Generate a secure SECRET_KEY"
            echo "- Update BACKEND_CORS_ORIGINS with your domain"
            echo "- Configure email settings"
        else
            echo ".env file already exists"
        fi
        ;;
    "staging")
        if [ ! -f ".env" ]; then
            echo "Creating staging .env file..."
            cp .env.example .env
            sed -i 's/ENVIRONMENT="development"/ENVIRONMENT="staging"/' .env
            echo "Please edit .env file for staging configuration"
        else
            echo ".env file already exists"
        fi
        ;;
    *)
        echo "Unknown environment: $ENVIRONMENT"
        echo "Available environments: development, staging, production"
        exit 1
        ;;
esac

# Set appropriate permissions
echo "Setting file permissions..."
chmod +x scripts/*.sh
chmod 600 .env 2>/dev/null || true

# Generate secret key if needed
if command -v openssl >/dev/null 2>&1; then
    SECRET_KEY=$(openssl rand -hex 32)
    echo ""
    echo "Generated SECRET_KEY: $SECRET_KEY"
    echo "Add this to your .env file:"
    echo "SECRET_KEY=\"$SECRET_KEY\""
fi

# Initialize database (development only)
if [ "$ENVIRONMENT" = "development" ]; then
    echo "Initializing development database..."
    if [ -f "backend/app/main.py" ]; then
        cd backend
        export PYTHONPATH="$PWD"
        python -c "from app.db.init_db import init_db; init_db()" || echo "Database initialization failed - run manually"
        cd ..
    fi
fi

echo ""
echo "Environment setup completed for: $ENVIRONMENT"
echo ""
echo "Next steps:"
case "$ENVIRONMENT" in
    "development")
        echo "1. Edit .env file with your settings"
        echo "2. Run: docker-compose up -d"
        echo "3. Access the application at http://localhost:3000"
        ;;
    "production")
        echo "1. IMPORTANT: Edit .env file with secure production values"
        echo "2. Set up SSL certificates in ./ssl/ directory"
        echo "3. Run: docker-compose -f docker-compose.prod.yml up -d"
        echo "4. Set up backup cron job: crontab -e"
        echo "   Add: 0 2 * * * /path/to/scripts/backup-database.sh"
        ;;
    "staging")
        echo "1. Edit .env file with staging settings"
        echo "2. Run: docker-compose -f docker-compose.prod.yml up -d"
        ;;
esac