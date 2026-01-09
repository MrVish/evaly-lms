# LMS Deployment Guide

This guide covers deployment of the Learning Management System (LMS) for different environments.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Environment Configuration](#environment-configuration)
- [Development Deployment](#development-deployment)
- [Production Deployment](#production-deployment)
- [Database Management](#database-management)
- [Monitoring and Maintenance](#monitoring-and-maintenance)
- [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements

- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **Git**: For cloning the repository
- **OpenSSL**: For generating secure keys (recommended)

### Minimum Hardware Requirements

#### Development
- **CPU**: 2 cores
- **RAM**: 4GB
- **Storage**: 10GB free space

#### Production
- **CPU**: 4 cores
- **RAM**: 8GB
- **Storage**: 50GB free space (more for user data and backups)

## Quick Start

### Development Environment

```bash
# Clone the repository
git clone <repository-url>
cd lms

# Set up development environment
./scripts/setup-environment.sh development

# Edit .env file with your settings
nano .env

# Start the application
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Documentation: http://localhost:8000/docs
```

### Production Environment

```bash
# Set up production environment
./scripts/setup-environment.sh production

# IMPORTANT: Edit .env with secure production values
nano .env

# Start production deployment
docker-compose -f docker-compose.prod.yml up -d

# Set up SSL (optional but recommended)
docker-compose -f docker-compose.prod.yml --profile with-ssl up -d
```

## Environment Configuration

### Environment Files

The application uses environment files for configuration:

- `.env.example` - Template with all available options
- `.env.production` - Production-specific template
- `.env` - Your actual configuration (created from templates)

### Key Configuration Options

#### Security Settings
```bash
# Generate a secure secret key
SECRET_KEY=$(openssl rand -hex 32)

# Set appropriate token expiration
ACCESS_TOKEN_EXPIRE_MINUTES=480  # 8 hours for production

# Configure CORS origins
BACKEND_CORS_ORIGINS="https://yourdomain.com,https://www.yourdomain.com"
```

#### Database Configuration
```bash
# SQLite (default)
DATABASE_URL="sqlite:///./data/lms.db"

# PostgreSQL (recommended for production)
DATABASE_URL="postgresql://user:password@localhost:5432/lms"
```

#### Rate Limiting
```bash
ENABLE_RATE_LIMITING=true
RATE_LIMIT_REQUESTS=60  # Requests per window
RATE_LIMIT_WINDOW=60    # Window in seconds
```

## Development Deployment

### Using Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild after code changes
docker-compose up -d --build
```

### Manual Development Setup

#### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Production Deployment

### Docker Compose Production

```bash
# Start production services
docker-compose -f docker-compose.prod.yml up -d

# With SSL proxy
docker-compose -f docker-compose.prod.yml --profile with-ssl up -d

# View production logs
docker-compose -f docker-compose.prod.yml logs -f

# Update application
git pull
docker-compose -f docker-compose.prod.yml up -d --build
```

### SSL Configuration

1. **Obtain SSL certificates** (Let's Encrypt, commercial CA, or self-signed)
2. **Place certificates in `./ssl/` directory**:
   - `cert.pem` - Certificate file
   - `key.pem` - Private key file
3. **Update nginx-proxy.conf** to uncomment SSL lines
4. **Start with SSL profile**:
   ```bash
   docker-compose -f docker-compose.prod.yml --profile with-ssl up -d
   ```

### Reverse Proxy Setup

The production configuration includes an optional nginx reverse proxy that provides:

- SSL termination
- Rate limiting
- Security headers
- Load balancing (for future scaling)

## Database Management

### Backup and Restore

#### Create Backup
```bash
# Automatic backup with timestamp
./scripts/backup-database.sh

# Named backup
./scripts/backup-database.sh my-backup-name

# Windows
scripts\backup-database.bat
```

#### Restore Backup
```bash
# Restore from backup
./scripts/restore-database.sh ./backups/lms-backup-20240101-120000.db

# List available backups
ls -la ./backups/
```

### Database Migrations

```bash
# Run migrations
./scripts/migrate-database.sh upgrade

# Check current version
./scripts/migrate-database.sh current

# View migration history
./scripts/migrate-database.sh history

# Rollback to specific version
./scripts/migrate-database.sh downgrade <revision>
```

### Automated Backups

Set up automated backups using cron:

```bash
# Edit crontab
crontab -e

# Add daily backup at 2 AM
0 2 * * * /path/to/lms/scripts/backup-database.sh

# Add weekly cleanup
0 3 * * 0 find /path/to/lms/backups -name "lms-backup-*.db" -mtime +30 -delete
```

## Monitoring and Maintenance

### Health Checks

The application provides several health check endpoints:

- `/health` - Comprehensive health status
- `/health/simple` - Simple health check for load balancers
- Frontend health check at `/health` (nginx)

### Log Management

#### View Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend

# Production logs
docker-compose -f docker-compose.prod.yml logs -f
```

#### Log Rotation
Production logs are stored in Docker volumes. Set up log rotation:

```bash
# Create logrotate configuration
sudo nano /etc/logrotate.d/lms

# Add configuration:
/var/lib/docker/volumes/lms_lms-logs/_data/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 644 root root
}
```

### Performance Monitoring

#### Resource Usage
```bash
# Monitor container resources
docker stats

# Check disk usage
df -h
du -sh ./data ./backups
```

#### Database Performance
```bash
# SQLite database size and stats
sqlite3 ./data/lms.db "PRAGMA database_list; PRAGMA table_info(users);"

# Check database integrity
sqlite3 ./data/lms.db "PRAGMA integrity_check;"
```

### Updates and Maintenance

#### Application Updates
```bash
# Pull latest code
git pull

# Backup database before update
./scripts/backup-database.sh pre-update-$(date +%Y%m%d)

# Update and restart
docker-compose -f docker-compose.prod.yml up -d --build

# Run any new migrations
./scripts/migrate-database.sh upgrade
```

#### Security Updates
```bash
# Update base images
docker-compose pull
docker-compose up -d --build

# Update dependencies
# Backend: Update requirements.txt and rebuild
# Frontend: Update package.json and rebuild
```

## Troubleshooting

### Common Issues

#### Database Connection Issues
```bash
# Check database file permissions
ls -la ./data/lms.db

# Verify database integrity
sqlite3 ./data/lms.db "PRAGMA integrity_check;"

# Reset database (CAUTION: This will delete all data)
rm ./data/lms.db
docker-compose restart backend
```

#### Container Issues
```bash
# Check container status
docker-compose ps

# View container logs
docker-compose logs backend
docker-compose logs frontend

# Restart specific service
docker-compose restart backend

# Rebuild containers
docker-compose up -d --build
```

#### Permission Issues
```bash
# Fix data directory permissions
sudo chown -R $USER:$USER ./data ./logs ./backups

# Fix script permissions
chmod +x scripts/*.sh
```

#### SSL Issues
```bash
# Verify SSL certificates
openssl x509 -in ./ssl/cert.pem -text -noout

# Test SSL configuration
openssl s_client -connect localhost:443 -servername localhost
```

### Performance Issues

#### High CPU Usage
- Check for runaway background jobs
- Monitor database query performance
- Consider scaling to multiple backend instances

#### High Memory Usage
- Monitor container memory usage with `docker stats`
- Check for memory leaks in application logs
- Consider increasing container memory limits

#### Slow Database Queries
- Enable SQLite query logging
- Add database indexes for frequently queried columns
- Consider migrating to PostgreSQL for better performance

### Getting Help

1. **Check application logs** first
2. **Review this documentation** for common solutions
3. **Check the GitHub issues** for known problems
4. **Create a new issue** with:
   - Environment details
   - Error messages
   - Steps to reproduce
   - Relevant log excerpts

## Security Considerations

### Production Security Checklist

- [ ] Change default SECRET_KEY
- [ ] Use HTTPS in production
- [ ] Configure proper CORS origins
- [ ] Enable rate limiting
- [ ] Set strong password policies
- [ ] Regular security updates
- [ ] Monitor access logs
- [ ] Backup encryption (if storing sensitive data)
- [ ] Network security (firewall, VPN)
- [ ] Regular security audits

### Backup Security

- Store backups in secure location
- Encrypt backups if they contain sensitive data
- Test backup restoration regularly
- Implement backup retention policies
- Monitor backup integrity

## Scaling Considerations

### Horizontal Scaling

The application is designed to support horizontal scaling:

1. **Load Balancer**: Use nginx or cloud load balancer
2. **Multiple Backend Instances**: Scale backend containers
3. **Shared Database**: Use PostgreSQL instead of SQLite
4. **Shared Storage**: Use network storage for file uploads
5. **Session Management**: Consider Redis for session storage

### Database Scaling

For high-traffic deployments:

1. **Migrate to PostgreSQL**: Better performance and features
2. **Connection Pooling**: Configure appropriate pool sizes
3. **Read Replicas**: For read-heavy workloads
4. **Database Monitoring**: Monitor query performance
5. **Indexing Strategy**: Optimize database indexes

This completes the deployment guide. For additional help, refer to the API documentation at `/docs` when the application is running.