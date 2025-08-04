# SmartyCrop AI - Comprehensive Deployment Plan

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Pre-Deployment Checklist](#pre-deployment-checklist)
3. [Step-by-Step Deployment Guide](#step-by-step-deployment-guide)
4. [Email Service Configuration](#email-service-configuration)
5. [Post-Deployment Configuration](#post-deployment-configuration)
6. [Security Hardening](#security-hardening)
7. [Monitoring & Maintenance](#monitoring--maintenance)
8. [Troubleshooting Guide](#troubleshooting-guide)

## System Requirements

### Hardware Requirements
- **CPU**: Minimum 4 cores, recommended 8 cores
- **RAM**: Minimum 8GB, recommended 16GB
- **Storage**: 100GB SSD minimum (for AI models, Docker images, and data)
- **Network**: Stable internet connection with ports 80, 443 open

### Operating System
- Ubuntu 20.04/22.04 LTS (recommended)
- Debian 11+
- CentOS 8+/Rocky Linux 8+
- Amazon Linux 2

## Pre-Deployment Checklist

- [ ] Domain name registered and DNS configured:
  - `smartycrop.com` (main domain)
  - `app.smartycrop.com` (frontend application) 
  - `api.smartycrop.com` (API backend)
- [ ] Server provisioned with SSH access
- [ ] Firewall rules configured (ports 22, 80, 443)
- [ ] SSL certificates ready (or Let's Encrypt configured)
- [ ] Email service provider credentials (SMTP)
- [ ] Stripe account and API keys
- [ ] Google/Apple OAuth credentials (optional)
- [ ] S3/storage credentials (optional)
- [ ] Backup strategy planned

## Step-by-Step Deployment Guide

### Phase 1: System Preparation

#### 1.1 Update System and Install Dependencies
```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Install essential packages
sudo apt install -y \
    curl \
    wget \
    git \
    vim \
    htop \
    ufw \
    fail2ban \
    certbot \
    python3-certbot-nginx \
    software-properties-common \
    ca-certificates \
    gnupg \
    lsb-release \
    make \
    jq
```

#### 1.2 Configure Firewall
```bash
# Enable UFW firewall
sudo ufw default deny incoming
sudo ufw default allow outgoing

# Allow SSH (adjust port if using custom SSH port)
sudo ufw allow 22/tcp

# Allow HTTP and HTTPS
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp

# Allow development ports (optional, for testing)
# sudo ufw allow 3000/tcp  # Frontend dev
# sudo ufw allow 8000/tcp  # API dev
# sudo ufw allow 5555/tcp  # Flower monitoring

# Enable firewall
sudo ufw --force enable
sudo ufw status
```

#### 1.3 Install Docker and Docker Compose
```bash
# Add Docker's official GPG key
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /usr/share/keyrings/docker-archive-keyring.gpg

# Add Docker repository
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/docker-archive-keyring.gpg] https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Install Docker Engine
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-compose-plugin

# Add current user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Verify Docker installation
docker --version
docker compose version

# Enable Docker to start on boot
sudo systemctl enable docker
sudo systemctl start docker

# Test Docker installation
docker run hello-world
```

### Phase 2: SSL Certificate Setup

#### 2.1 Option A: Let's Encrypt (Recommended)
```bash
# Stop nginx if running
sudo systemctl stop nginx 2>/dev/null || true

# Generate certificates using certbot standalone
sudo certbot certonly --standalone \
    -d smartycrop.com \
    -d www.smartycrop.com \
    -d app.smartycrop.com \
    -d api.smartycrop.com \
    --non-interactive \
    --agree-tos \
    --email admin@smartycrop.com

# Create SSL directory for the application
mkdir -p ~/smartycrop/ssl

# Copy certificates to application directory
sudo cp /etc/letsencrypt/live/smartycrop.com/fullchain.pem ~/smartycrop/ssl/
sudo cp /etc/letsencrypt/live/smartycrop.com/privkey.pem ~/smartycrop/ssl/
sudo chown -R $USER:$USER ~/smartycrop/ssl/

# Set proper permissions
chmod 600 ~/smartycrop/ssl/*

# Set up auto-renewal
sudo crontab -e
# Add this line to root's crontab:
# 0 3 * * * certbot renew --quiet --post-hook "docker compose -f /home/$USER/smartycrop/docker-compose.prod.yml restart nginx"
```

#### 2.2 Option B: Commercial SSL Certificate
```bash
# Create SSL directory
mkdir -p ~/smartycrop/ssl

# Copy your commercial certificates
cp /path/to/your/certificate.crt ~/smartycrop/ssl/fullchain.pem
cp /path/to/your/private.key ~/smartycrop/ssl/privkey.pem

# Set proper permissions
chmod 600 ~/smartycrop/ssl/*
```

### Phase 3: Application Deployment

#### 3.1 Clone Repository and Setup
```bash
# Create application directory
mkdir -p ~/smartycrop
cd ~/smartycrop

# Clone the repository (replace with your repository URL)
git clone https://github.com/bluebellzh/iconExtractor.git .

# Verify we're on the production branch
git checkout fix/smartycrop-branding-and-login

# List available files to confirm
ls -la
```

#### 3.2 Environment Configuration

**Create Production Environment File:**
```bash
# The repository includes .env.production as a template
# Copy it to .env for Docker Compose to use automatically
cp .env.production .env

# Edit the production environment variables
vim .env
```

**Critical Production Environment Variables to Update:**

```bash
# === SECURITY (MUST CHANGE) ===
SECRET_KEY=your_super_secret_key_here_minimum_32_chars  # Generate: openssl rand -hex 32
JWT_SECRET_KEY=your_jwt_secret_key_here  # Generate: openssl rand -hex 32

# === DATABASE ===
DB_NAME=smartycrop
DB_USER=postgres
DB_PASSWORD=your_strong_db_password_here  # Generate: openssl rand -base64 32
DATABASE_URL=postgresql+asyncpg://postgres:your_strong_db_password_here@postgres:5432/smartycrop

# === REDIS ===
REDIS_PASSWORD=your_strong_redis_password  # Generate: openssl rand -base64 32
REDIS_URL=redis://:your_strong_redis_password@redis:6379/0
CELERY_BROKER_URL=redis://:your_strong_redis_password@redis:6379/1
CELERY_RESULT_BACKEND=redis://:your_strong_redis_password@redis:6379/2

# === DOMAINS (Update to your actual domains) ===
API_BASE_URL=https://api.smartycrop.com
FRONTEND_URL=https://app.smartycrop.com
NEXT_PUBLIC_API_URL=https://api.smartycrop.com

# === EMAIL CONFIGURATION (See Email Service section below) ===
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-smtp-username@gmail.com
SMTP_PASSWORD=your-app-specific-password
FROM_EMAIL=noreply@smartycrop.com
FROM_NAME=SmartyCrop
SMTP_USE_TLS=true

# === STRIPE PAYMENTS (Use your actual Stripe keys) ===
STRIPE_SECRET_KEY=sk_live_your_stripe_secret_key_here
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret_here
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_live_your_stripe_publishable_key_here

# === OAUTH (Optional - configure if using OAuth) ===
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
APPLE_TEAM_ID=your-apple-team-id
APPLE_KEY_ID=your-apple-key-id
APPLE_PRIVATE_KEY_PATH=env/AuthKey_your-key-id.p8

# === STORAGE (Configure based on your choice) ===
STORAGE_BACKEND=local  # or 's3' for AWS S3
# If using S3:
# S3_ENDPOINT_URL=https://s3.amazonaws.com
# S3_ACCESS_KEY_ID=your-s3-access-key
# S3_SECRET_ACCESS_KEY=your-s3-secret-key
# S3_BUCKET_NAME=smartycrop-production
# S3_REGION=us-east-1

# === AI SERVICES (Optional) ===
RUNWARE_API_KEY=your-runware-api-key-if-using
ENABLE_RUNWARE_PORTRAIT=false

# === MONITORING ===
FLOWER_USER=admin
FLOWER_PASSWORD=your_flower_password  # Generate: openssl rand -base64 16
```

#### 3.3 Deploy Application
```bash
# Ensure we're in the correct directory
cd ~/smartycrop

# Build and start all services (this may take 10-15 minutes)
./build.sh --production

# Monitor deployment progress
docker compose -f docker-compose.prod.yml logs -f

# In another terminal, check service status
docker compose -f docker-compose.prod.yml ps
```

**Expected Output:**
```
NAME                      IMAGE                    COMMAND                  SERVICE    STATUS
smartycrop_api            iconextractor-api        "/bin/bash /app/entr…"   api        Up (healthy)
smartycrop_beat           iconextractor-beat       "celery -A worker.ce…"   beat       Up
smartycrop_cleanup        iconextractor-cleanup    "python -m app.servi…"   cleanup    Up
smartycrop_flower         iconextractor-flower     "celery -A worker.ce…"   flower     Up
smartycrop_frontend       iconextractor-frontend   "docker-entrypoint.s…"   frontend   Up (healthy)
smartycrop_nginx          nginx:alpine             "/docker-entrypoint.…"   nginx      Up
smartycrop_postgres       postgres:15-alpine       "docker-entrypoint.s…"   postgres   Up (healthy)
smartycrop_redis          redis:7-alpine           "docker-entrypoint.s…"   redis      Up (healthy)
smartycrop_worker         iconextractor-worker     "/app/worker_entrypo…"   worker     Up
```

#### 3.4 Verify Deployment
```bash
# Test API health
curl -s http://localhost:8000/api/v1/health | jq .

# Expected response:
# {
#   "status": "healthy",
#   "version": "1.0.0",
#   "timestamp": "2025-08-04T19:32:44.655757",
#   "services": {
#     "database": "healthy",
#     "redis": "healthy", 
#     "storage": "healthy"
#   }
# }

# Test frontend (should return HTML)
curl -s http://localhost:3000/ | head -10

# Check database tables
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -d smartycrop -c "\dt"
```

## Email Service Configuration

The application supports multiple email providers. Choose one based on your needs:

### Option 1: Gmail SMTP (Simple, good for testing)

**Setup Steps:**
1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password:**
   - Go to [Google Account Settings](https://myaccount.google.com/apppasswords)
   - Select "Mail" and generate an app-specific password
   - Copy the 16-character password

**Environment Variables:**
```bash
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-gmail@gmail.com
SMTP_PASSWORD=your-16-char-app-password
FROM_EMAIL=noreply@smartycrop.com
FROM_NAME=SmartyCrop
SMTP_USE_TLS=true
```

### Option 2: SendGrid (Recommended for production)

**Setup Steps:**
1. **Sign up** at [SendGrid](https://sendgrid.com)
2. **Verify your domain** (smartycrop.com)
3. **Create API Key:**
   - Go to Settings → API Keys
   - Create API Key with "Mail Send" permissions
   - Copy the API key

**Environment Variables:**
```bash
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=your-sendgrid-api-key
FROM_EMAIL=noreply@smartycrop.com
FROM_NAME=SmartyCrop
SMTP_USE_TLS=true
```

**DNS Records to Add:**
```
# Add these CNAME records to your DNS
em1234.smartycrop.com → u1234.wl.sendgrid.net
s1._domainkey.smartycrop.com → s1.domainkey.u1234.wl.sendgrid.net
s2._domainkey.smartycrop.com → s2.domainkey.u1234.wl.sendgrid.net
```

### Option 3: AWS SES (For AWS deployments)

**Setup Steps:**
1. **Enable SES** in AWS Console
2. **Verify your domain** (smartycrop.com)
3. **Create SMTP credentials** in SES console
4. **Request production access** (removes sending limits)

**Environment Variables:**
```bash
SMTP_HOST=email-smtp.us-east-1.amazonaws.com
SMTP_PORT=587
SMTP_USER=your-ses-smtp-username
SMTP_PASSWORD=your-ses-smtp-password
FROM_EMAIL=noreply@smartycrop.com
FROM_NAME=SmartyCrop
SMTP_USE_TLS=true
```

### Option 4: Mailgun (Alternative)

**Setup Steps:**
1. **Sign up** at [Mailgun](https://mailgun.com)
2. **Add and verify** your domain
3. **Get SMTP credentials** from dashboard

**Environment Variables:**
```bash
SMTP_HOST=smtp.mailgun.org
SMTP_PORT=587
SMTP_USER=postmaster@mg.smartycrop.com
SMTP_PASSWORD=your-mailgun-smtp-password
FROM_EMAIL=noreply@smartycrop.com
FROM_NAME=SmartyCrop
SMTP_USE_TLS=true
```

### Test Email Configuration

After configuring your email service:

```bash
# Test email sending
docker compose -f docker-compose.prod.yml exec api python -c "
import asyncio
from app.services.email_service import send_email

async def test_email():
    try:
        await send_email(
            to_email='your-test-email@example.com',
            subject='SmartyCrop Test Email',
            html_content='<h1>Email Configuration Test</h1><p>If you receive this, email is working!</p>'
        )
        print('✅ Email sent successfully!')
    except Exception as e:
        print(f'❌ Email failed: {e}')

asyncio.run(test_email())
"
```

### Email Templates Location

Email templates are located in:
- `api/app/templates/email/` - HTML email templates
- Customize these templates for your branding

## Post-Deployment Configuration

### 1. Configure DNS Records

Set up these DNS records with your domain provider:

```bash
# A Records (replace YOUR_SERVER_IP with your actual server IP)
smartycrop.com       A    YOUR_SERVER_IP
app.smartycrop.com   A    YOUR_SERVER_IP  
api.smartycrop.com   A    YOUR_SERVER_IP
www.smartycrop.com   A    YOUR_SERVER_IP

# Optional: AAAA records for IPv6
# smartycrop.com       AAAA YOUR_IPV6_ADDRESS
```

### 2. Configure Stripe Webhooks

**Setup Steps:**
1. **Log into Stripe Dashboard**
2. **Go to Developers → Webhooks**
3. **Add endpoint:** `https://api.smartycrop.com/api/v1/payments/stripe/webhook`
4. **Select events:**
   - `checkout.session.completed`
   - `payment_intent.succeeded`
   - `payment_intent.payment_failed`
   - `customer.subscription.created`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
   - `invoice.payment_succeeded`
   - `invoice.payment_failed`

5. **Copy webhook secret** and update your `.env`:
   ```bash
   STRIPE_WEBHOOK_SECRET=whsec_your_actual_webhook_secret_here
   ```

6. **Restart API** to apply changes:
   ```bash
   docker compose -f docker-compose.prod.yml restart api
   ```

### 3. Create Admin User (Optional)

```bash
# Create an admin user for system administration
docker compose -f docker-compose.prod.yml exec api python -c "
import asyncio
from app.services.user_service import UserService
from app.core.database import get_session

async def create_admin():
    async for session in get_session():
        user_service = UserService(session)
        try:
            admin_user = await user_service.create_user(
                email='admin@smartycrop.com',
                password='your-secure-admin-password',
                role='admin'
            )
            print(f'✅ Admin user created: {admin_user.email}')
        except Exception as e:
            print(f'❌ Admin creation failed: {e}')
        break

asyncio.run(create_admin())
"
```

### 4. Set Up Health Monitoring

**Create monitoring script:**
```bash
# Create monitoring directory
mkdir -p ~/smartycrop/monitoring

# Create health check script
cat > ~/smartycrop/monitoring/health_check.sh << 'EOF'
#!/bin/bash
HEALTH_URL="https://api.smartycrop.com/api/v1/health"
EMAIL="admin@smartycrop.com"

# Check API health
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" "$HEALTH_URL")

if [ "$RESPONSE" -ne 200 ]; then
    echo "❌ SmartyCrop API is down (HTTP $RESPONSE)" | mail -s "SmartyCrop Alert: API Down" "$EMAIL"
    echo "$(date): API health check failed (HTTP $RESPONSE)" >> ~/smartycrop/logs/health.log
else
    echo "$(date): API health check passed" >> ~/smartycrop/logs/health.log
fi

# Check disk space
DISK_USAGE=$(df / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ "$DISK_USAGE" -gt 85 ]; then
    echo "⚠️ Disk usage is at ${DISK_USAGE}%" | mail -s "SmartyCrop Alert: High Disk Usage" "$EMAIL"
fi

# Check memory usage
MEM_USAGE=$(free | awk '/Mem/ {printf "%.0f", $3/$2 * 100}')
if [ "$MEM_USAGE" -gt 90 ]; then
    echo "⚠️ Memory usage is at ${MEM_USAGE}%" | mail -s "SmartyCrop Alert: High Memory Usage" "$EMAIL"
fi
EOF

# Make executable
chmod +x ~/smartycrop/monitoring/health_check.sh

# Create logs directory
mkdir -p ~/smartycrop/logs

# Add to crontab (check every 5 minutes)
crontab -e
# Add this line:
# */5 * * * * /home/$USER/smartycrop/monitoring/health_check.sh
```

### 5. Configure Backup System

**Create backup script:**
```bash
cat > ~/smartycrop/backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/home/$USER/backups"
DATE=$(date +%Y%m%d_%H%M%S)
DB_PASSWORD=$(grep DB_PASSWORD ~/smartycrop/.env | cut -d'=' -f2)

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Backup database
echo "🗄️ Backing up database..."
docker compose -f ~/smartycrop/docker-compose.prod.yml exec -T postgres pg_dump -U postgres smartycrop | gzip > "$BACKUP_DIR/smartycrop_db_$DATE.sql.gz"

# Backup environment file
cp ~/smartycrop/.env "$BACKUP_DIR/env_$DATE.backup"

# Backup SSL certificates
tar -czf "$BACKUP_DIR/ssl_$DATE.tar.gz" -C ~/smartycrop ssl/

# Keep only last 7 days of backups
find "$BACKUP_DIR" -name "smartycrop_*" -mtime +7 -delete
find "$BACKUP_DIR" -name "env_*" -mtime +7 -delete
find "$BACKUP_DIR" -name "ssl_*" -mtime +7 -delete

echo "✅ Backup completed: $BACKUP_DIR"

# Optional: Upload to S3 (uncomment if using AWS)
# aws s3 cp "$BACKUP_DIR/smartycrop_db_$DATE.sql.gz" s3://your-backup-bucket/
EOF

chmod +x ~/smartycrop/backup.sh

# Add to crontab (daily at 2 AM)
crontab -e
# Add this line:
# 0 2 * * * /home/$USER/smartycrop/backup.sh
```

## Security Hardening

### 1. SSH Security
```bash
# Create backup of SSH config
sudo cp /etc/ssh/sshd_config /etc/ssh/sshd_config.backup

# Edit SSH configuration
sudo vim /etc/ssh/sshd_config

# Recommended settings:
# Port 2222                    # Change default port
# PermitRootLogin no           # Disable root login
# PasswordAuthentication no    # Disable password auth (use keys only)
# PubkeyAuthentication yes     # Enable key-based auth
# MaxAuthTries 3               # Limit auth attempts
# ClientAliveInterval 300      # Keep alive interval
# ClientAliveCountMax 2        # Max keep alive

# Restart SSH service
sudo systemctl restart sshd

# Update firewall for new SSH port
sudo ufw allow 2222/tcp
sudo ufw delete allow 22/tcp
```

### 2. Fail2Ban Configuration
```bash
# Configure fail2ban for Docker and nginx
sudo vim /etc/fail2ban/jail.local

# Add:
[DEFAULT]
bantime = 3600
findtime = 600
maxretry = 5

[nginx-limit-req]
enabled = true
filter = nginx-limit-req
action = iptables-multiport[name=ReqLimit, port="http,https"]
logpath = /var/lib/docker/containers/*/*-json.log
findtime = 600
maxretry = 10

[sshd]
enabled = true
port = 2222
maxretry = 3

# Restart fail2ban
sudo systemctl restart fail2ban
sudo systemctl enable fail2ban
```

### 3. Docker Security
```bash
# Enable Docker Content Trust
echo 'export DOCKER_CONTENT_TRUST=1' >> ~/.bashrc
source ~/.bashrc

# Set up Docker daemon configuration
sudo vim /etc/docker/daemon.json

# Add:
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  },
  "live-restore": true,
  "userland-proxy": false
}

# Restart Docker
sudo systemctl restart docker
```

### 4. Network Security
```bash
# Install and configure network monitoring
sudo apt install -y iftop nethogs

# Set up iptables rules for additional security
sudo iptables -A INPUT -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
sudo iptables -A INPUT -p icmp --icmp-type echo-request -j ACCEPT
sudo iptables -A INPUT -i lo -j ACCEPT
sudo iptables -A INPUT -j DROP

# Save iptables rules
sudo iptables-save > /etc/iptables/rules.v4
```

## Monitoring & Maintenance

### Accessing Service Interfaces

**Flower (Celery Monitoring):**
- URL: `http://your-server-ip:5555`
- Login: admin / your_flower_password
- Use SSH tunnel for security: `ssh -L 5555:localhost:5555 user@your-server`

**Database Access:**
```bash
# Connect to PostgreSQL
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -d smartycrop

# Common queries
SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM extraction_jobs;
SELECT * FROM users WHERE role = 'admin';
```

**Redis Monitoring:**
```bash
# Connect to Redis
docker compose -f docker-compose.prod.yml exec redis redis-cli -a your_redis_password

# Monitor Redis stats
INFO stats
MONITOR
```

### Log Management

**View Service Logs:**
```bash
# All services
docker compose -f docker-compose.prod.yml logs -f

# Specific service
docker compose -f docker-compose.prod.yml logs -f api
docker compose -f docker-compose.prod.yml logs -f worker
docker compose -f docker-compose.prod.yml logs -f nginx

# Export logs to file
docker compose -f docker-compose.prod.yml logs --since="24h" > ~/smartycrop/logs/app_$(date +%Y%m%d).log
```

**Log Rotation Setup:**
```bash
# Create logrotate configuration
sudo vim /etc/logrotate.d/smartycrop

# Add:
/home/$USER/smartycrop/logs/*.log {
    daily
    missingok
    rotate 14
    compress
    notifempty
    create 644 $USER $USER
    copytruncate
}
```

### Performance Monitoring

**Resource Usage:**
```bash
# Monitor Docker container resources
docker stats --no-stream

# Monitor system resources
htop
iotop
df -h
free -h

# Monitor network
ss -tuln
netstat -i
```

**Database Performance:**
```bash
# Check database connections
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -c "
SELECT count(*) as active_connections 
FROM pg_stat_activity 
WHERE state = 'active';
"

# Check slow queries
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -c "
SELECT query, mean_time, calls 
FROM pg_stat_statements 
ORDER BY mean_time DESC 
LIMIT 10;
"
```

### Maintenance Tasks

**Daily:**
```bash
# Health check
curl -s https://api.smartycrop.com/api/v1/health | jq .

# Check disk space
df -h

# Check memory usage
free -h

# Review recent logs
docker compose -f docker-compose.prod.yml logs --tail=100 --since="1h"
```

**Weekly:**
```bash
# Update system packages
sudo apt update && sudo apt list --upgradable

# Clean Docker system
docker system prune -f

# Check SSL certificate expiry
openssl x509 -in ~/smartycrop/ssl/fullchain.pem -noout -dates

# Review error logs
grep -i error ~/smartycrop/logs/*.log
```

**Monthly:**
```bash
# Apply system updates
sudo apt update && sudo apt upgrade -y

# Update Docker images
cd ~/smartycrop
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml up -d

# Audit database
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -d smartycrop -c "VACUUM ANALYZE;"

# Review backup integrity
ls -la ~/backups/
gunzip -t ~/backups/smartycrop_db_*.sql.gz
```

## Troubleshooting Guide

### Common Issues and Solutions

#### 1. Services Won't Start
```bash
# Check container status
docker compose -f docker-compose.prod.yml ps

# Check logs for specific service
docker compose -f docker-compose.prod.yml logs api
docker compose -f docker-compose.prod.yml logs postgres

# Common fixes:
# - Check environment variables in .env
# - Verify Docker volumes exist: docker volume ls
# - Check port conflicts: ss -tuln | grep :8000
# - Restart problematic service: docker compose -f docker-compose.prod.yml restart api
```

#### 2. Database Connection Issues
```bash
# Test database connectivity
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -l

# Check if database exists
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -c "\l" | grep smartycrop

# Recreate database if needed (⚠️ THIS WILL DELETE ALL DATA)
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -c "DROP DATABASE IF EXISTS smartycrop;"
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres -c "CREATE DATABASE smartycrop;"

# Restart API to reconnect
docker compose -f docker-compose.prod.yml restart api
```

#### 3. SSL Certificate Issues
```bash
# Check certificate validity
openssl x509 -in ~/smartycrop/ssl/fullchain.pem -noout -dates

# Renew Let's Encrypt certificates
sudo certbot renew --force-renewal

# Copy new certificates
sudo cp /etc/letsencrypt/live/smartycrop.com/fullchain.pem ~/smartycrop/ssl/
sudo cp /etc/letsencrypt/live/smartycrop.com/privkey.pem ~/smartycrop/ssl/
sudo chown -R $USER:$USER ~/smartycrop/ssl/

# Restart nginx
docker compose -f docker-compose.prod.yml restart nginx
```

#### 4. Email Not Sending
```bash
# Check email service logs
docker compose -f docker-compose.prod.yml logs api | grep -i email

# Test SMTP connection
docker compose -f docker-compose.prod.yml exec api python -c "
import smtplib
from email.mime.text import MIMEText
import os

smtp_host = os.getenv('SMTP_HOST')
smtp_port = int(os.getenv('SMTP_PORT'))
smtp_user = os.getenv('SMTP_USER')
smtp_password = os.getenv('SMTP_PASSWORD')

try:
    server = smtplib.SMTP(smtp_host, smtp_port)
    server.starttls()
    server.login(smtp_user, smtp_password)
    print('✅ SMTP connection successful')
    server.quit()
except Exception as e:
    print(f'❌ SMTP connection failed: {e}')
"

# Verify environment variables
docker compose -f docker-compose.prod.yml exec api env | grep SMTP
```

#### 5. High Memory/CPU Usage
```bash
# Identify resource-heavy containers
docker stats --no-stream

# Scale down workers if needed
docker compose -f docker-compose.prod.yml up -d --scale worker=1

# Restart memory-heavy services
docker compose -f docker-compose.prod.yml restart worker api

# Check for memory leaks in logs
docker compose -f docker-compose.prod.yml logs worker | grep -i "memory\|oom"
```

#### 6. Storage Issues
```bash
# Check disk usage
df -h
du -sh ~/smartycrop/*

# Clean up Docker resources
docker system prune -f
docker volume prune -f

# Clean application logs
find ~/smartycrop/logs -name "*.log" -mtime +7 -delete

# Check storage configuration
docker compose -f docker-compose.prod.yml exec api python -c "
from app.core.config import settings
print(f'Storage backend: {settings.STORAGE_BACKEND}')
print(f'Local storage path: {settings.LOCAL_STORAGE_PATH}')
"
```

#### 7. Network Connectivity Issues
```bash
# Test internal network connectivity
docker compose -f docker-compose.prod.yml exec api ping postgres
docker compose -f docker-compose.prod.yml exec api ping redis

# Check nginx configuration
docker compose -f docker-compose.prod.yml exec nginx nginx -t

# Test external API access
curl -I https://api.smartycrop.com/api/v1/health

# Check DNS resolution
nslookup smartycrop.com
nslookup api.smartycrop.com
```

### Emergency Procedures

#### Complete System Restart
```bash
# Stop all services
docker compose -f docker-compose.prod.yml down

# Wait for services to stop completely
sleep 30

# Start services in order
docker compose -f docker-compose.prod.yml up -d postgres redis
sleep 30
docker compose -f docker-compose.prod.yml up -d api worker beat cleanup
sleep 15
docker compose -f docker-compose.prod.yml up -d frontend nginx flower

# Monitor startup
docker compose -f docker-compose.prod.yml logs -f
```

#### Database Recovery from Backup
```bash
# Stop application services (keep postgres running)
docker compose -f docker-compose.prod.yml stop api worker beat cleanup

# Restore database from backup
gunzip -c ~/backups/smartycrop_db_YYYYMMDD_HHMMSS.sql.gz | \
docker compose -f docker-compose.prod.yml exec -T postgres psql -U postgres smartycrop

# Restart application services
docker compose -f docker-compose.prod.yml start api worker beat cleanup

# Verify restoration
curl -s https://api.smartycrop.com/api/v1/health | jq .
```

#### Rollback to Previous Version
```bash
# Stop services
docker compose -f docker-compose.prod.yml down

# Backup current state
cp .env .env.backup.$(date +%s)

# Checkout previous version
git log --oneline -10  # Find previous commit
git checkout <previous-commit-hash>

# Restore previous environment if needed
# cp .env.backup.previous .env

# Redeploy
./build.sh --production

# Monitor rollback
docker compose -f docker-compose.prod.yml logs -f
```

## Performance Optimization

### 1. Database Optimization
```bash
# Analyze and optimize database
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres smartycrop -c "
VACUUM ANALYZE;
REINDEX DATABASE smartycrop;
"

# Check database statistics
docker compose -f docker-compose.prod.yml exec postgres psql -U postgres smartycrop -c "
SELECT schemaname, tablename, n_tup_ins, n_tup_upd, n_tup_del 
FROM pg_stat_user_tables;
"
```

### 2. Redis Optimization
```bash
# Check Redis memory usage
docker compose -f docker-compose.prod.yml exec redis redis-cli -a your_redis_password info memory

# Optimize Redis configuration if needed
# Add to docker-compose.prod.yml redis command:
# - --maxmemory-policy allkeys-lru
# - --save 900 1 300 10 60 10000
```

### 3. Application Performance
```bash
# Monitor API response times
curl -w "@-" -o /dev/null -s "https://api.smartycrop.com/api/v1/health" <<'EOF'
     time_namelookup:  %{time_namelookup}\n
        time_connect:  %{time_connect}\n
     time_appconnect:  %{time_appconnect}\n
    time_pretransfer:  %{time_pretransfer}\n
       time_redirect:  %{time_redirect}\n
  time_starttransfer:  %{time_starttransfer}\n
                     ----------\n
          time_total:  %{time_total}\n
EOF

# Scale workers based on load
docker compose -f docker-compose.prod.yml up -d --scale worker=3
```

## Deployment Checklist Summary

### Pre-Deployment
- [ ] Server provisioned and accessible via SSH
- [ ] Domain DNS records configured
- [ ] SSL certificates obtained
- [ ] Email service provider configured
- [ ] Stripe account set up (if using payments)
- [ ] OAuth providers configured (if using)

### System Setup
- [ ] System packages updated
- [ ] Docker and Docker Compose installed
- [ ] Firewall configured
- [ ] Fail2ban configured
- [ ] SSH hardened

### Application Deployment
- [ ] Repository cloned
- [ ] Environment variables configured in .env
- [ ] SSL certificates copied to ~/smartycrop/ssl/
- [ ] Production build completed: `./build.sh --production`
- [ ] All services running and healthy
- [ ] API health check passing: `curl https://api.smartycrop.com/api/v1/health`

### Post-Deployment
- [ ] Email sending tested and working
- [ ] Stripe webhooks configured and tested
- [ ] Admin user created
- [ ] Health monitoring configured
- [ ] Backup system set up
- [ ] DNS propagation verified
- [ ] SSL certificates working (https://)
- [ ] Performance monitoring enabled

### Security & Maintenance
- [ ] SSH key-only authentication enabled
- [ ] Firewall rules verified
- [ ] Log rotation configured
- [ ] Monitoring alerts configured
- [ ] Documentation shared with team
- [ ] Rollback procedure tested

## Support Contacts

- **Technical Issues**: Create issue on [GitHub repository](https://github.com/bluebellzh/iconExtractor/issues)
- **Security Issues**: security@smartycrop.com
- **Business Inquiries**: business@smartycrop.com

---

**🎉 Congratulations!** You've successfully deployed SmartyCrop AI in production. This comprehensive setup ensures security, scalability, and maintainability.

For additional help, refer to the application logs and monitoring dashboards, or create an issue in the GitHub repository.