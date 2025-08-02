# SmartyCrop AI - Comprehensive Deployment Plan

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Pre-Deployment Checklist](#pre-deployment-checklist)
3. [Step-by-Step Deployment Guide](#step-by-step-deployment-guide)
4. [Post-Deployment Configuration](#post-deployment-configuration)
5. [Security Hardening](#security-hardening)
6. [Monitoring & Maintenance](#monitoring--maintenance)
7. [Troubleshooting Guide](#troubleshooting-guide)

## System Requirements

### Hardware Requirements
- **CPU**: Minimum 4 cores, recommended 8 cores
- **RAM**: Minimum 8GB, recommended 16GB
- **Storage**: 50GB SSD minimum (for AI models, Docker images, and data)
- **Network**: Stable internet connection with ports 80, 443 open

### Operating System
- Ubuntu 20.04/22.04 LTS (recommended)
- Debian 11+
- CentOS 8+/Rocky Linux 8+
- Amazon Linux 2

## Pre-Deployment Checklist

- [ ] Domain names registered and DNS configured:
  - `smartycrop.ai` (main domain)
  - `app.smartycrop.ai` (frontend application)
  - `api.smartycrop.ai` (API backend)
- [ ] Server provisioned with SSH access
- [ ] Firewall rules configured (ports 22, 80, 443, 5432, 6379)
- [ ] Backup strategy planned
- [ ] SSL certificates ready (or Let's Encrypt configured)
- [ ] Email service provider credentials (SMTP)
- [ ] Stripe account and API keys
- [ ] Google OAuth credentials (optional)
- [ ] S3/storage credentials (optional)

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
    make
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

# Allow Docker Swarm ports (if using clustering)
# sudo ufw allow 2377/tcp
# sudo ufw allow 7946/tcp
# sudo ufw allow 7946/udp
# sudo ufw allow 4789/udp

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
```

### Phase 2: SSL Certificate Setup

#### 2.1 Option A: Let's Encrypt (Recommended)
```bash
# Create directory for Let's Encrypt
sudo mkdir -p /etc/letsencrypt
sudo mkdir -p /var/www/certbot

# Generate certificates using certbot
sudo certbot certonly --standalone \
    -d smartycrop.ai \
    -d www.smartycrop.ai \
    -d app.smartycrop.ai \
    -d api.smartycrop.ai \
    --non-interactive \
    --agree-tos \
    --email admin@smartycrop.ai

# Create SSL directory for the application
mkdir -p ~/smartycrop/ssl

# Copy certificates
sudo cp /etc/letsencrypt/live/smartycrop.ai/fullchain.pem ~/smartycrop/ssl/
sudo cp /etc/letsencrypt/live/smartycrop.ai/privkey.pem ~/smartycrop/ssl/
sudo chown -R $USER:$USER ~/smartycrop/ssl/

# Set up auto-renewal
sudo crontab -e
# Add this line:
# 0 3 * * * certbot renew --quiet --post-hook "docker exec smartycrop_nginx nginx -s reload"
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

#### 3.1 Clone Repository and Configure
```bash
# Create application directory
mkdir -p ~/smartycrop
cd ~/smartycrop

# Clone the repository
git clone https://github.com/YOUR_USERNAME/iconExtractor.git .

# Create required Docker volumes
docker volume create smartycrop_postgres_data
docker volume create smartycrop_redis_data
docker volume create smartycrop_storage_data
docker volume create smartycrop_celery_beat_data
docker volume create smartycrop_ai_models
```

#### 3.2 Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit environment variables
vim .env
```

**Critical Production Environment Variables:**
```bash
# === ENVIRONMENT ===
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=<generate-long-random-string>  # Use: openssl rand -hex 32

# === DATABASE ===
DB_NAME=smartycrop
DB_USER=smartycrop_user
DB_PASSWORD=<strong-password>  # Use: openssl rand -base64 32
DATABASE_URL=postgresql+asyncpg://smartycrop_user:<password>@postgres:5432/smartycrop

# === REDIS ===
REDIS_PASSWORD=<strong-password>  # Use: openssl rand -base64 32
REDIS_URL=redis://:<password>@redis:6379/0
CELERY_BROKER_URL=redis://:<password>@redis:6379/1
CELERY_RESULT_BACKEND=redis://:<password>@redis:6379/2

# === API CONFIGURATION ===
API_BASE_URL=https://api.smartycrop.ai
FRONTEND_URL=https://app.smartycrop.ai
NEXT_PUBLIC_API_URL=https://api.smartycrop.ai

# === STRIPE PAYMENT ===
STRIPE_SECRET_KEY=sk_live_<your-stripe-secret-key>
STRIPE_WEBHOOK_SECRET=whsec_<your-webhook-secret>
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_live_<your-publishable-key>

# Stripe Product IDs
STRIPE_POINTS_SMALL_PRICE_ID=price_<your-10-points-price-id>
STRIPE_POINTS_MEDIUM_PRICE_ID=price_<your-50-points-price-id>
STRIPE_POINTS_LARGE_PRICE_ID=price_<your-100-points-price-id>
STRIPE_MONTHLY_PLAN_PRICE_ID=price_<your-monthly-plan-id>
STRIPE_ANNUAL_PLAN_PRICE_ID=price_<your-annual-plan-id>

# === EMAIL CONFIGURATION ===
SMTP_HOST=smtp.gmail.com  # Or your SMTP provider
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=<app-specific-password>
SMTP_FROM_ADDRESS=noreply@smartycrop.ai
SMTP_FROM_NAME=SmartyCrop AI
SMTP_USE_TLS=true

# === OAUTH (Optional) ===
GOOGLE_CLIENT_ID=<your-google-client-id>
GOOGLE_CLIENT_SECRET=<your-google-client-secret>
GOOGLE_REDIRECT_URI=https://api.smartycrop.ai/api/v1/auth/oauth/google/callback

# === STORAGE ===
STORAGE_BACKEND=s3  # or 'local' for local storage
S3_ENDPOINT_URL=https://s3.amazonaws.com
S3_ACCESS_KEY_ID=<your-s3-access-key>
S3_SECRET_ACCESS_KEY=<your-s3-secret-key>
S3_BUCKET_NAME=smartycrop-production
S3_REGION=us-east-1

# === AI CONFIGURATION ===
RUNWARE_API_KEY=<your-runware-api-key>
ENABLE_RUNWARE_PORTRAIT=true
RUNWARE_MODEL=runware:110@1
RUNWARE_COST_LIMIT_PER_DAY=100.0

# === SECURITY ===
CORS_ORIGINS=["https://app.smartycrop.ai","https://smartycrop.ai","https://api.smartycrop.ai"]
RATE_LIMIT_ENABLED=true
PROMETHEUS_ENABLED=true

# === RESOURCE LIMITS ===
API_CPU_LIMIT=2
API_MEMORY_LIMIT=4G
WORKER_CPU_LIMIT=1
WORKER_MEMORY_LIMIT=2G
```

#### 3.3 Deploy with Docker Compose
```bash
# Build and start all services
docker compose -f docker-compose.production.yml up -d

# Monitor deployment progress
docker compose -f docker-compose.production.yml logs -f

# Verify all services are running
docker compose -f docker-compose.production.yml ps
```

### Phase 4: Email Server Configuration

#### 4.1 Gmail SMTP Setup (Recommended for small deployments)
1. Enable 2-factor authentication on your Gmail account
2. Generate an App Password:
   - Go to https://myaccount.google.com/apppasswords
   - Select "Mail" and generate password
   - Use this password in SMTP_PASSWORD

#### 4.2 SendGrid Setup (Recommended for production)
```bash
# Sign up at https://sendgrid.com
# Get API key and configure:
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=<your-sendgrid-api-key>
```

#### 4.3 AWS SES Setup (For AWS deployments)
```bash
# Configure AWS SES
SMTP_HOST=email-smtp.us-east-1.amazonaws.com
SMTP_PORT=587
SMTP_USER=<your-ses-smtp-username>
SMTP_PASSWORD=<your-ses-smtp-password>
```

### Phase 5: Database Setup and Migration

```bash
# Run database migrations
docker compose -f docker-compose.production.yml exec api alembic upgrade head

# Create initial admin user (optional)
docker compose -f docker-compose.production.yml exec api python -c "
from app.core.auth import create_admin_user
import asyncio
asyncio.run(create_admin_user('admin@smartycrop.ai', 'secure-password'))
"

# Verify database
docker compose -f docker-compose.production.yml exec postgres psql -U smartycrop_user -d smartycrop -c "\dt"
```

### Phase 6: Configure Nginx and Domain

The production nginx configuration is already included in `nginx.prod.conf`. Ensure your DNS records point to your server:

```bash
# A Records
smartycrop.ai     → YOUR_SERVER_IP
app.smartycrop.ai → YOUR_SERVER_IP
api.smartycrop.ai → YOUR_SERVER_IP
www.smartycrop.ai → YOUR_SERVER_IP
```

## Post-Deployment Configuration

### 1. Configure Stripe Webhooks
1. Log into Stripe Dashboard
2. Go to Developers → Webhooks
3. Add endpoint: `https://api.smartycrop.ai/api/v1/payments/stripe/webhook`
4. Select events:
   - `checkout.session.completed`
   - `payment_intent.succeeded`
   - `customer.subscription.created`
   - `customer.subscription.updated`
   - `customer.subscription.deleted`
5. Copy the webhook secret to your `.env` file

### 2. Set Up Monitoring

#### 2.1 Health Check Monitoring
```bash
# Add to crontab
*/5 * * * * curl -f https://api.smartycrop.ai/api/v1/health || echo "API is down" | mail -s "SmartyCrop API Alert" admin@smartycrop.ai
```

#### 2.2 Log Aggregation
```bash
# Create log directory
mkdir -p ~/smartycrop/logs

# Configure Docker logging
# Add to docker-compose.production.yml for each service:
# logging:
#   driver: "json-file"
#   options:
#     max-size: "10m"
#     max-file: "3"
```

#### 2.3 Prometheus & Grafana (Optional)
```bash
# Add monitoring stack
cd ~/smartycrop
wget https://raw.githubusercontent.com/prometheus/prometheus/main/documentation/examples/prometheus.yml
# Configure prometheus.yml with your endpoints
```

### 3. Backup Configuration

#### 3.1 Automated Database Backups
```bash
# Create backup script
cat > ~/smartycrop/backup.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/home/ubuntu/backups"
DATE=$(date +%Y%m%d_%H%M%S)
DB_CONTAINER="smartycrop_postgres"

# Create backup directory
mkdir -p $BACKUP_DIR

# Backup database
docker exec $DB_CONTAINER pg_dump -U smartycrop_user smartycrop | gzip > $BACKUP_DIR/smartycrop_$DATE.sql.gz

# Keep only last 7 days of backups
find $BACKUP_DIR -name "smartycrop_*.sql.gz" -mtime +7 -delete

# Optional: Upload to S3
# aws s3 cp $BACKUP_DIR/smartycrop_$DATE.sql.gz s3://your-backup-bucket/
EOF

chmod +x ~/smartycrop/backup.sh

# Add to crontab
crontab -e
# Add: 0 2 * * * /home/ubuntu/smartycrop/backup.sh
```

## Security Hardening

### 1. SSH Security
```bash
# Edit SSH configuration
sudo vim /etc/ssh/sshd_config

# Recommended settings:
# PermitRootLogin no
# PasswordAuthentication no
# PubkeyAuthentication yes
# Port 2222  # Change default port

sudo systemctl restart sshd
```

### 2. Fail2Ban Configuration
```bash
# Configure fail2ban for Docker
sudo vim /etc/fail2ban/jail.local

# Add:
[nginx-limit-req]
enabled = true
filter = nginx-limit-req
action = iptables-multiport[name=ReqLimit, port="http,https"]
logpath = /var/lib/docker/containers/*/*-json.log
findtime = 600
maxretry = 10

sudo systemctl restart fail2ban
```

### 3. Docker Security
```bash
# Enable Docker Content Trust
export DOCKER_CONTENT_TRUST=1

# Run security scan
docker scout cves smartycrop_api
```

## Monitoring & Maintenance

### Daily Tasks
- Check application health: `curl https://api.smartycrop.ai/api/v1/health`
- Monitor disk usage: `df -h`
- Check Docker logs: `docker compose -f docker-compose.production.yml logs --tail=100`

### Weekly Tasks
- Review error logs
- Check backup integrity
- Update Docker images if needed
- Review security alerts

### Monthly Tasks
- Update system packages: `sudo apt update && sudo apt upgrade`
- Review and rotate logs
- Audit user access and API keys
- Performance review

### Monitoring Commands
```bash
# View real-time logs
docker compose -f docker-compose.production.yml logs -f

# Check resource usage
docker stats

# Monitor Celery tasks
docker compose -f docker-compose.production.yml exec flower celery -A worker.celery_app flower

# Database connections
docker compose -f docker-compose.production.yml exec postgres psql -U smartycrop_user -c "SELECT count(*) FROM pg_stat_activity;"

# Redis monitoring
docker compose -f docker-compose.production.yml exec redis redis-cli -a $REDIS_PASSWORD info stats
```

## Troubleshooting Guide

### Common Issues and Solutions

#### 1. Services Won't Start
```bash
# Check logs
docker compose -f docker-compose.production.yml logs [service-name]

# Common fixes:
# - Check environment variables in .env
# - Verify Docker volumes exist
# - Ensure ports are not already in use
```

#### 2. Database Connection Issues
```bash
# Test database connection
docker compose -f docker-compose.production.yml exec api python -c "
from app.models.database import engine
print('Database connected successfully')
"

# Reset database if needed
docker compose -f docker-compose.production.yml down -v
docker volume rm smartycrop_postgres_data
# Then redeploy
```

#### 3. SSL Certificate Issues
```bash
# Renew certificates
sudo certbot renew --force-renewal

# Copy new certificates
sudo cp /etc/letsencrypt/live/smartycrop.ai/* ~/smartycrop/ssl/

# Restart nginx
docker compose -f docker-compose.production.yml restart nginx
```

#### 4. Email Not Sending
```bash
# Test email configuration
docker compose -f docker-compose.production.yml exec api python -c "
from app.services.email_service import EmailService
from app.core.config import settings
import asyncio

async def test():
    email = EmailService(
        smtp_host=settings.SMTP_HOST,
        smtp_port=settings.SMTP_PORT,
        smtp_user=settings.SMTP_USER,
        smtp_password=settings.SMTP_PASSWORD,
        from_email=settings.SMTP_FROM_ADDRESS
    )
    await email.send_email('test@example.com', 'Test', '<p>Test</p>')

asyncio.run(test())
"
```

#### 5. High Memory Usage
```bash
# Check memory usage by container
docker stats --no-stream

# Restart specific service
docker compose -f docker-compose.production.yml restart worker

# Scale down workers if needed
docker compose -f docker-compose.production.yml up -d --scale worker=2
```

## Rollback Procedure

If deployment fails:

```bash
# Stop all services
docker compose -f docker-compose.production.yml down

# Restore database from backup
docker compose -f docker-compose.production.yml up -d postgres
cat /path/to/backup.sql | docker exec -i smartycrop_postgres psql -U smartycrop_user smartycrop

# Checkout previous version
git checkout <previous-commit>

# Redeploy
docker compose -f docker-compose.production.yml up -d
```

## Support Contacts

- **Technical Issues**: Create issue on GitHub repository
- **Security Issues**: security@smartycrop.ai
- **Business Inquiries**: business@smartycrop.ai

## Deployment Checklist Summary

- [ ] System updated and dependencies installed
- [ ] Docker and Docker Compose installed
- [ ] Firewall configured
- [ ] SSL certificates obtained and configured
- [ ] Repository cloned and configured
- [ ] Environment variables set in .env
- [ ] Docker volumes created
- [ ] Services deployed with docker-compose
- [ ] Database migrations run
- [ ] Email service tested
- [ ] Stripe webhooks configured
- [ ] DNS records configured
- [ ] Health monitoring set up
- [ ] Backup automation configured
- [ ] Security hardening completed
- [ ] Documentation shared with team

---

This deployment plan ensures a production-ready, secure, and scalable deployment of SmartyCrop AI.