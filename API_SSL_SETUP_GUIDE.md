# SSL Setup Guide for api.smartycrop.com

This guide explains how to set up SSL/TLS encryption for api.smartycrop.com.

## Prerequisites

1. **Domain Configuration**: Ensure `api.smartycrop.com` DNS A record points to your server's IP
2. **Server Access**: Root or sudo access to the server
3. **Ports**: Ensure ports 80 and 443 are open in your firewall
4. **Email**: Valid email address for Let's Encrypt notifications
5. **No conflicting services**: Ensure no other services are using ports 80 or 443

## Quick Start

```bash
# 1. Test domain configuration
sudo ./test-api-domain.sh

# 2. Obtain SSL certificate
sudo ./setup-api-ssl.sh

# 3. Deploy with SSL
sudo ./deploy-api-ssl.sh
```

## Detailed Setup Steps

### 1. DNS Configuration

Add an A record for `api.smartycrop.com` pointing to your server:

```
Type: A
Name: api
Value: YOUR_SERVER_IP
TTL: 300 (5 minutes for testing, increase later)
```

### 2. Environment Configuration

Create or update `.env.production` with:

```bash
# SSL Email for Let's Encrypt
SSL_EMAIL=admin@smartycrop.com

# API Configuration
API_BASE_URL=https://api.smartycrop.com
CORS_ORIGINS=["https://api.smartycrop.com","https://smartycrop.com","https://www.smartycrop.com"]
```

### 3. Obtain SSL Certificate

Run the setup script:

```bash
# For production certificate
sudo ./setup-api-ssl.sh

# For testing (staging certificate)
sudo STAGING=1 ./setup-api-ssl.sh
```

The script will:
- Create necessary directories
- Generate DH parameters
- Request certificate from Let's Encrypt
- Configure automatic renewal

### 4. Deploy with SSL

```bash
# Deploy the API with SSL support
sudo ./deploy-api-ssl.sh
```

### 5. Verify SSL Setup

Test the SSL configuration:

```bash
# Check API health
curl https://api.smartycrop.com/api/v1/health

# Check SSL certificate
openssl s_client -connect api.smartycrop.com:443 -servername api.smartycrop.com

# Test with SSL Labs (optional)
# Visit: https://www.ssllabs.com/ssltest/analyze.html?d=api.smartycrop.com
```

## Configuration Files

### nginx.api.ssl.conf

The main nginx configuration for SSL includes:
- TLS 1.2 and 1.3 support
- Strong cipher suites
- HSTS headers
- Rate limiting
- WebSocket support

### docker-compose.api-ssl.yml

Docker Compose override file that:
- Configures nginx with SSL
- Sets up certbot for automatic renewal
- Mounts SSL certificates

## Certificate Management

### Manual Renewal

```bash
# Force renewal
docker exec smartycrop_certbot certbot renew --force-renewal

# Check certificate expiry
docker exec smartycrop_certbot certbot certificates
```

### Automatic Renewal

Certbot automatically checks for renewal twice daily. Monitor with:

```bash
# View renewal logs
docker logs smartycrop_certbot

# Check renewal timer
docker exec smartycrop_certbot cat /etc/cron.d/certbot
```

## Troubleshooting

### Certificate Request Failed

1. **Connection Refused Error**:
   - Ensure no other service is using port 80
   - Check if DNS points to correct server: `./test-api-domain.sh`
   - Verify firewall allows port 80: `sudo ufw allow 80/tcp`
   - Stop any conflicting containers: `docker ps | grep :80`

2. **DNS not propagated**: 
   - Wait for DNS to propagate (use `dig api.smartycrop.com`)
   - Verify with: `nslookup api.smartycrop.com`

3. **Port 80 blocked**: 
   - Ensure firewall allows port 80 for ACME challenge
   - Check with: `sudo netstat -tlnp | grep :80`

4. **Rate limits**: 
   - Use staging certificates for testing with `STAGING=1`

### SSL Not Working

1. **Check nginx logs**: 
   ```bash
   docker logs smartycrop_nginx_api
   ```

2. **Verify certificate paths**:
   ```bash
   ls -la ./certbot/conf/live/api.smartycrop.com/
   ```

3. **Test nginx configuration**:
   ```bash
   docker exec smartycrop_nginx_api nginx -t
   ```

### Connection Refused

1. **Check if services are running**:
   ```bash
   docker-compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml ps
   ```

2. **Check port bindings**:
   ```bash
   sudo netstat -tlnp | grep -E ':80|:443'
   ```

## Security Best Practices

1. **Regular Updates**: Keep nginx and certbot images updated
2. **Certificate Monitoring**: Set up alerts for certificate expiry
3. **Security Headers**: Review and update security headers as needed
4. **DH Parameters**: Regenerate DH parameters periodically
5. **Access Logs**: Monitor access logs for suspicious activity

## Monitoring

### Health Checks

```bash
# API health
curl https://api.smartycrop.com/api/v1/health

# Nginx status
docker exec smartycrop_nginx_api nginx -s status
```

### Logs

```bash
# All logs
docker-compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml logs -f

# Nginx logs only
docker logs -f smartycrop_nginx_api

# Certbot logs
docker logs -f smartycrop_certbot
```

## Backup

Important files to backup:
- `./certbot/conf/` - SSL certificates and configuration
- `.env.production` - Environment configuration
- `nginx.api.ssl.conf` - Nginx configuration

## Updates and Maintenance

### Update nginx
```bash
docker-compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml pull nginx
docker-compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml up -d nginx
```

### Update certbot
```bash
docker-compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml pull certbot
docker-compose -f docker-compose.prod.yml -f docker-compose.api-ssl.yml up -d certbot
```

## Support

For issues:
1. Check the troubleshooting section
2. Review logs for errors
3. Ensure DNS is properly configured
4. Verify firewall rules