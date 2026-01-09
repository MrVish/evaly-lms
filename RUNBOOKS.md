# LMS Operational Runbooks

This document contains step-by-step procedures for common operational tasks and incident response.

## Table of Contents

- [Emergency Procedures](#emergency-procedures)
- [Routine Maintenance](#routine-maintenance)
- [Incident Response](#incident-response)
- [Performance Issues](#performance-issues)
- [Data Recovery](#data-recovery)
- [Security Incidents](#security-incidents)

## Emergency Procedures

### System Down - Complete Outage

**Symptoms**: Application completely inaccessible, all health checks failing

**Immediate Actions**:
1. **Check system status**:
   ```bash
   docker-compose ps
   curl -f http://localhost/health || echo "Health check failed"
   ```

2. **Check system resources**:
   ```bash
   df -h  # Disk space
   free -h  # Memory
   top  # CPU usage
   ```

3. **Restart services**:
   ```bash
   docker-compose -f docker-compose.prod.yml restart
   ```

4. **If restart fails, rebuild**:
   ```bash
   docker-compose -f docker-compose.prod.yml down
   docker-compose -f docker-compose.prod.yml up -d --build
   ```

5. **Check logs for errors**:
   ```bash
   docker-compose -f docker-compose.prod.yml logs --tail=100
   ```

**Escalation**: If system doesn't recover within 15 minutes, contact system administrator.

### Database Corruption

**Symptoms**: Database integrity errors, data inconsistencies

**Immediate Actions**:
1. **Stop application**:
   ```bash
   docker-compose -f docker-compose.prod.yml stop backend
   ```

2. **Check database integrity**:
   ```bash
   sqlite3 ./data/lms.db "PRAGMA integrity_check;"
   ```

3. **If corruption detected, restore from backup**:
   ```bash
   # Find latest backup
   ls -la ./backups/lms-backup-*.db | tail -5
   
   # Restore (replace with actual backup file)
   ./scripts/restore-database.sh ./backups/lms-backup-YYYYMMDD-HHMMSS.db
   ```

4. **Restart application**:
   ```bash
   docker-compose -f docker-compose.prod.yml start backend
   ```

### Disk Space Full

**Symptoms**: Application errors, backup failures, slow performance

**Immediate Actions**:
1. **Check disk usage**:
   ```bash
   df -h
   du -sh ./data ./logs ./backups
   ```

2. **Clean up old backups**:
   ```bash
   find ./backups -name "lms-backup-*.db" -mtime +7 -delete
   ```

3. **Clean up logs**:
   ```bash
   docker-compose -f docker-compose.prod.yml logs --tail=1000 > recent-logs.txt
   docker system prune -f
   ```

4. **If still full, emergency cleanup**:
   ```bash
   # Remove old Docker images
   docker image prune -a -f
   
   # Remove unused volumes
   docker volume prune -f
   ```

## Routine Maintenance

### Daily Checks

**Time**: Every morning at 9 AM

1. **System health check**:
   ```bash
   curl -f http://localhost/health
   docker-compose -f docker-compose.prod.yml ps
   ```

2. **Check disk space**:
   ```bash
   df -h | grep -E "(/$|/var)"
   ```

3. **Review error logs**:
   ```bash
   docker-compose -f docker-compose.prod.yml logs --since=24h | grep -i error
   ```

4. **Verify backup completion**:
   ```bash
   ls -la ./backups/lms-backup-$(date +%Y%m%d)*.db
   ```

### Weekly Maintenance

**Time**: Every Sunday at 2 AM

1. **Create manual backup**:
   ```bash
   ./scripts/backup-database.sh weekly-$(date +%Y%m%d)
   ```

2. **Update system packages** (if applicable):
   ```bash
   # Update Docker images
   docker-compose -f docker-compose.prod.yml pull
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Clean up old backups**:
   ```bash
   find ./backups -name "lms-backup-*.db" -mtime +30 -delete
   ```

4. **Database maintenance**:
   ```bash
   sqlite3 ./data/lms.db "VACUUM; ANALYZE;"
   ```

5. **Review system metrics**:
   ```bash
   docker stats --no-stream
   ```

### Monthly Maintenance

**Time**: First Sunday of each month

1. **Security updates**:
   ```bash
   # Pull latest base images
   docker-compose -f docker-compose.prod.yml pull
   docker-compose -f docker-compose.prod.yml up -d --build
   ```

2. **Database integrity check**:
   ```bash
   sqlite3 ./data/lms.db "PRAGMA integrity_check;"
   ```

3. **Performance review**:
   - Review application logs for performance issues
   - Check database query performance
   - Monitor resource usage trends

4. **Backup verification**:
   ```bash
   # Test restore process with recent backup
   LATEST_BACKUP=$(ls -t ./backups/lms-backup-*.db | head -1)
   sqlite3 "$LATEST_BACKUP" "PRAGMA integrity_check;"
   ```

## Incident Response

### High CPU Usage

**Threshold**: CPU usage > 80% for more than 5 minutes

**Investigation Steps**:
1. **Identify the cause**:
   ```bash
   docker stats --no-stream
   top -p $(docker inspect --format '{{.State.Pid}}' $(docker-compose ps -q backend))
   ```

2. **Check for runaway processes**:
   ```bash
   docker-compose -f docker-compose.prod.yml logs backend --tail=100 | grep -i error
   ```

3. **Check database queries**:
   ```bash
   # Enable SQLite query logging if needed
   sqlite3 ./data/lms.db ".timer on" ".explain on"
   ```

**Resolution**:
- If caused by background jobs: Restart backend service
- If caused by database queries: Optimize queries or add indexes
- If persistent: Scale horizontally or upgrade hardware

### High Memory Usage

**Threshold**: Memory usage > 90%

**Investigation Steps**:
1. **Check container memory usage**:
   ```bash
   docker stats --no-stream
   free -h
   ```

2. **Identify memory leaks**:
   ```bash
   docker-compose -f docker-compose.prod.yml logs backend | grep -i "memory\|oom"
   ```

**Resolution**:
- Restart affected containers
- Increase container memory limits if needed
- Investigate application code for memory leaks

### Database Connection Issues

**Symptoms**: Connection timeouts, database locked errors

**Investigation Steps**:
1. **Check database file**:
   ```bash
   ls -la ./data/lms.db
   lsof ./data/lms.db  # Check if file is locked
   ```

2. **Check database connections**:
   ```bash
   sqlite3 ./data/lms.db "PRAGMA database_list;"
   ```

**Resolution**:
1. **Restart backend service**:
   ```bash
   docker-compose -f docker-compose.prod.yml restart backend
   ```

2. **If database is locked**:
   ```bash
   # Find and kill processes using the database
   fuser -k ./data/lms.db
   ```

### Authentication Issues

**Symptoms**: Users cannot log in, token validation errors

**Investigation Steps**:
1. **Check JWT configuration**:
   ```bash
   # Verify SECRET_KEY is set
   docker-compose -f docker-compose.prod.yml exec backend env | grep SECRET_KEY
   ```

2. **Check authentication logs**:
   ```bash
   docker-compose -f docker-compose.prod.yml logs backend | grep -i "auth\|token\|login"
   ```

**Resolution**:
- Verify SECRET_KEY hasn't changed
- Check token expiration settings
- Restart backend service if needed

## Performance Issues

### Slow Response Times

**Threshold**: Response time > 5 seconds

**Investigation Checklist**:
1. **Check system resources**:
   ```bash
   docker stats --no-stream
   iostat -x 1 5  # If available
   ```

2. **Check database performance**:
   ```bash
   # Enable query timing
   sqlite3 ./data/lms.db ".timer on"
   ```

3. **Check network connectivity**:
   ```bash
   ping -c 5 localhost
   curl -w "@curl-format.txt" -o /dev/null -s http://localhost/health
   ```

**Optimization Actions**:
- Add database indexes for slow queries
- Optimize application code
- Consider caching frequently accessed data
- Scale horizontally if needed

### Database Performance Issues

**Investigation Steps**:
1. **Analyze database size**:
   ```bash
   sqlite3 ./data/lms.db "SELECT name, COUNT(*) FROM sqlite_master WHERE type='table' GROUP BY name;"
   ```

2. **Check for missing indexes**:
   ```bash
   sqlite3 ./data/lms.db ".schema" | grep -i index
   ```

**Optimization Actions**:
- Run VACUUM and ANALYZE
- Add appropriate indexes
- Consider archiving old data
- Migrate to PostgreSQL for better performance

## Data Recovery

### Accidental Data Deletion

**Immediate Actions**:
1. **Stop the application immediately**:
   ```bash
   docker-compose -f docker-compose.prod.yml stop
   ```

2. **Identify the scope of deletion**:
   - Check application logs for deletion events
   - Identify affected tables/records

3. **Restore from backup**:
   ```bash
   # Find backup before deletion occurred
   ls -la ./backups/lms-backup-*.db
   
   # Restore appropriate backup
   ./scripts/restore-database.sh ./backups/lms-backup-YYYYMMDD-HHMMSS.db
   ```

4. **Verify data integrity**:
   ```bash
   sqlite3 ./data/lms.db "PRAGMA integrity_check;"
   ```

5. **Restart application**:
   ```bash
   docker-compose -f docker-compose.prod.yml start
   ```

### Partial Data Recovery

**For selective data recovery**:
1. **Create temporary database from backup**:
   ```bash
   cp ./backups/lms-backup-YYYYMMDD-HHMMSS.db ./temp-recovery.db
   ```

2. **Extract specific data**:
   ```bash
   sqlite3 ./temp-recovery.db "SELECT * FROM users WHERE deleted_at IS NULL;" > recovered-users.sql
   ```

3. **Import into current database**:
   ```bash
   sqlite3 ./data/lms.db < recovered-users.sql
   ```

## Security Incidents

### Suspected Breach

**Immediate Actions**:
1. **Isolate the system**:
   ```bash
   # Stop external access
   docker-compose -f docker-compose.prod.yml stop nginx-proxy
   ```

2. **Preserve evidence**:
   ```bash
   # Copy logs
   docker-compose -f docker-compose.prod.yml logs > incident-logs-$(date +%Y%m%d-%H%M%S).txt
   
   # Create database backup
   ./scripts/backup-database.sh incident-backup-$(date +%Y%m%d-%H%M%S)
   ```

3. **Check for unauthorized access**:
   ```bash
   # Review authentication logs
   grep -i "failed\|unauthorized\|suspicious" incident-logs-*.txt
   ```

4. **Change all credentials**:
   - Generate new SECRET_KEY
   - Force password reset for all users
   - Rotate any API keys

### Suspicious Activity

**Investigation Steps**:
1. **Check access logs**:
   ```bash
   docker-compose -f docker-compose.prod.yml logs nginx-proxy | grep -E "(40[0-9]|50[0-9])"
   ```

2. **Monitor failed login attempts**:
   ```bash
   docker-compose -f docker-compose.prod.yml logs backend | grep -i "login.*failed"
   ```

3. **Check for unusual patterns**:
   - Multiple failed logins from same IP
   - Access to sensitive endpoints
   - Unusual time patterns

**Response Actions**:
- Block suspicious IP addresses
- Enable additional logging
- Notify security team
- Consider temporary rate limiting

### Data Breach Response

**Immediate Actions**:
1. **Contain the breach**:
   ```bash
   docker-compose -f docker-compose.prod.yml down
   ```

2. **Assess the damage**:
   - Identify compromised data
   - Determine breach timeline
   - Check backup integrity

3. **Notify stakeholders**:
   - Internal security team
   - Legal team (if required)
   - Affected users (if required)

4. **Recovery steps**:
   - Patch security vulnerabilities
   - Restore from clean backup
   - Implement additional security measures
   - Monitor for continued threats

## Contact Information

### Emergency Contacts

- **System Administrator**: [Contact Information]
- **Database Administrator**: [Contact Information]
- **Security Team**: [Contact Information]
- **Management**: [Contact Information]

### Escalation Matrix

1. **Level 1**: System Administrator (0-30 minutes)
2. **Level 2**: Senior Technical Lead (30-60 minutes)
3. **Level 3**: Management (60+ minutes or security incidents)

### External Support

- **Hosting Provider**: [Contact Information]
- **Security Consultant**: [Contact Information]
- **Backup Service**: [Contact Information]

---

**Note**: This runbook should be reviewed and updated quarterly. All procedures should be tested in a non-production environment before implementation.