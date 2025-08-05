# SmartyCrop SSL Setup Guide

## Overview
This guide explains how to set up SSL certificates for SmartyCrop using Let's Encrypt.

## Prerequisites
- Domains must be pointing to your server:
  - smartycrop.com
  - www.smartycrop.com
- Ports 80 and 443 must be open in your firewall
- Docker and Docker Compose must be installed

## Initial SSL Setup

### 1. Stop Current Services (if running)
```bash
docker-compose -f docker-compose.prod.yml down
```

### 2. Set Your Email for SSL Notifications
```bash
export SSL_EMAIL="your-email@example.com"
```

### 3. Run the SSL Initialization Script
```bash
# For production certificates:
./init-ssl.sh

# For testing with staging certificates:
USE_STAGING=true ./init-ssl.sh
```

### 4. Verify Installation
The script will automatically:
- Generate DH parameters for enhanced security
- Request SSL certificates from Let's Encrypt
- Configure nginx with SSL
- Start all services with HTTPS enabled

## Managing Services with SSL

### Start Services
```bash
docker-compose -f docker-compose.prod.yml -f docker-compose.ssl.yml up -d
```

### Stop Services
```bash
docker-compose -f docker-compose.prod.yml -f docker-compose.ssl.yml down
```

### View Logs
```bash
# All services
docker-compose -f docker-compose.prod.yml -f docker-compose.ssl.yml logs -f

# Nginx only
docker logs -f smartycrop_nginx

# Certbot only
docker logs -f smartycrop_certbot
```

### Restart Services
```bash
docker-compose -f docker-compose.prod.yml -f docker-compose.ssl.yml restart
```

## Certificate Management

### Automatic Renewal
Certificates are automatically checked for renewal weekly by the Certbot container. Certbot will only renew certificates when they're within 30 days of expiry. No manual intervention required.

### Manual Renewal
If needed, you can manually trigger renewal:
```bash
./renew-ssl.sh
```

### Check Certificate Status
```bash
docker exec smartycrop_certbot certbot certificates
```

## Troubleshooting

### Certificate Request Fails
1. **Check DNS**: Ensure all domains resolve to your server
   ```bash
   dig +short smartycrop.com
   dig +short www.smartycrop.com
   dig +short app.smartycrop.com
   dig +short api.smartycrop.com
   ```

2. **Check Ports**: Ensure ports 80 and 443 are accessible
   ```bash
   sudo netstat -tlnp | grep -E ':80|:443'
   ```

3. **Check Nginx Logs**:
   ```bash
   docker logs smartycrop_nginx
   ```

### SSL Not Working
1. **Verify Certificate Files**:
   ```bash
   ls -la ./certbot/conf/live/smartycrop.com/
   ```

2. **Check Nginx Configuration**:
   ```bash
   docker exec smartycrop_nginx nginx -t
   ```

3. **Verify HTTPS Redirect**:
   ```bash
   curl -I http://smartycrop.com
   ```

## Security Best Practices

### SSL Configuration
- TLS 1.2 and 1.3 only
- Strong cipher suites
- OCSP stapling enabled
- Session caching configured
- HSTS enabled with preload

### Headers
- X-Frame-Options: SAMEORIGIN
- X-Content-Type-Options: nosniff
- X-XSS-Protection: 1; mode=block
- Strict-Transport-Security
- Content-Security-Policy

## Monitoring

### Certificate Expiry
Check certificate expiration dates:
```bash
docker exec smartycrop_certbot certbot certificates
```

### SSL Test
Test your SSL configuration:
- https://www.ssllabs.com/ssltest/analyze.html?d=smartycrop.com

## Backup

### Backup Certificates
```bash
tar -czf certbot-backup-$(date +%Y%m%d).tar.gz ./certbot/conf/
```

### Restore Certificates
```bash
tar -xzf certbot-backup-YYYYMMDD.tar.gz
```

## Important URLs After SSL Setup
- Main Site: https://www.smartycrop.com
- Application: https://app.smartycrop.com  
- API: https://api.smartycrop.com
- API Docs: https://api.smartycrop.com/api/docs

## Notes
- Let's Encrypt certificates are valid for 90 days
- Automatic renewal runs every 12 hours
- Rate limits: 50 certificates per registered domain per week
- Always test with staging certificates first to avoid rate limits