# Production Deployment Guide

## Overview

This guide walks you through deploying the Full-Stack FastAPI application to production as a SaaS platform.

---

## Pre-Deployment Checklist

### ✅ Required Services

- [ ] **PostgreSQL Database** (AWS RDS, Google Cloud SQL, or self-hosted)
- [ ] **Redis Cache** (AWS ElastiCache, Redis Cloud, or self-hosted)
- [ ] **Cloud Storage** (AWS S3, Google Cloud Storage)
- [ ] **Email Service** (SendGrid, AWS SES, Mailgun)
- [ ] **Domain Name** (registered and DNS configured)
- [ ] **SSL Certificate** (Let's Encrypt, AWS ACM)
- [ ] **Monitoring** (Sentry account for error tracking)

### ✅ Configuration Files

- [ ] `.env.production` created from template
- [ ] All `CHANGE_THIS` values replaced with real secrets
- [ ] Database credentials configured
- [ ] Email service configured
- [ ] Cloud storage credentials added

### ✅ Security

- [ ] Strong `SECRET_KEY` generated (256-bit random)
- [ ] Strong database password set
- [ ] Strong admin password set
- [ ] HTTPS enabled
- [ ] CORS origins restricted to your domain
- [ ] Rate limiting enabled

---

## Deployment Options

### Option 1: Docker Compose (Recommended for Small-Medium Scale)

**Best for**: 1-10K users, single server deployment

#### Step 1: Prepare Server

```bash
# SSH into your server
ssh user@your-server.com

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo apt install docker-compose-plugin -y

# Create app directory
mkdir -p /opt/app
cd /opt/app
```

#### Step 2: Upload Files

```bash
# From your local machine
scp -r . user@your-server.com:/opt/app/

# Or use Git
git clone https://github.com/yourusername/your-repo.git /opt/app
```

#### Step 3: Configure Environment

```bash
# Copy production environment template
cp .env.production.template .env.production

# Edit with your values
nano .env.production
```

#### Step 4: Build and Deploy

```bash
# Build images
docker compose -f docker-compose.prod.yml build

# Run database migrations
docker compose -f docker-compose.prod.yml run backend alembic upgrade head

# Start services
docker compose -f docker-compose.prod.yml up -d

# Check logs
docker compose -f docker-compose.prod.yml logs -f
```

#### Step 5: Verify Deployment

```bash
# Check health
curl http://localhost:8000/api/v1/health

# Check all services
docker compose -f docker-compose.prod.yml ps
```

---

### Option 2: AWS ECS/Fargate (Recommended for Scale)

**Best for**: 10K+ users, auto-scaling needed

#### Prerequisites

- AWS Account
- AWS CLI installed
- Terraform installed (optional but recommended)

#### Step 1: Create ECR Repository

```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com

# Create repository
aws ecr create-repository --repository-name your-app-backend

# Build and push image
docker build -f Dockerfile.prod -t your-app-backend .
docker tag your-app-backend:latest YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/your-app-backend:latest
docker push YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/your-app-backend:latest
```

#### Step 2: Set Up RDS (PostgreSQL)

```bash
# Create RDS instance
aws rds create-db-instance \
    --db-instance-identifier your-app-db \
    --db-instance-class db.t3.micro \
    --engine postgres \
    --master-username admin \
    --master-user-password YOUR_DB_PASSWORD \
    --allocated-storage 20 \
    --vpc-security-group-ids sg-xxxxx \
    --db-subnet-group-name your-subnet-group
```

#### Step 3: Set Up ElastiCache (Redis)

```bash
# Create Redis cluster
aws elasticache create-cache-cluster \
    --cache-cluster-id your-app-redis \
    --cache-node-type cache.t3.micro \
    --engine redis \
    --num-cache-nodes 1 \
    --security-group-ids sg-xxxxx
```

#### Step 4: Create ECS Cluster

```bash
# Create cluster
aws ecs create-cluster --cluster-name your-app-cluster

# Create task definition (use JSON file)
aws ecs register-task-definition --cli-input-json file://task-definition.json

# Create service
aws ecs create-service \
    --cluster your-app-cluster \
    --service-name your-app-service \
    --task-definition your-app-task \
    --desired-count 2 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={subnets=[subnet-xxxxx],securityGroups=[sg-xxxxx],assignPublicIp=ENABLED}"
```

---

### Option 3: Kubernetes (For Large Scale)

**Best for**: 100K+ users, multi-region deployment

See `infrastructure/k8s/README.md` for Kubernetes deployment guide.

---

## Post-Deployment Tasks

### 1. Run Database Migrations

```bash
# Docker Compose
docker compose -f docker-compose.prod.yml exec backend alembic upgrade head

# ECS
aws ecs run-task --cluster your-app-cluster --task-definition migration-task
```

### 2. Create Super Admin User

```bash
# Docker Compose
docker compose -f docker-compose.prod.yml exec backend python -m app.initial_data

# Or manually via API
curl -X POST https://your-domain.com/api/v1/users/signup \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@yourdomain.com",
    "password": "YourStrongPassword",
    "full_name": "Admin User"
  }'
```

### 3. Configure DNS

```bash
# Point your domain to your server/load balancer
# A Record: yourdomain.com -> YOUR_SERVER_IP
# CNAME: www.yourdomain.com -> yourdomain.com
# CNAME: api.yourdomain.com -> yourdomain.com
```

### 4. Set Up SSL Certificate

#### Option A: Let's Encrypt (Free)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo certbot renew --dry-run
```

#### Option B: AWS Certificate Manager

```bash
# Request certificate
aws acm request-certificate \
    --domain-name yourdomain.com \
    --subject-alternative-names www.yourdomain.com api.yourdomain.com \
    --validation-method DNS

# Add DNS validation records
# Attach to load balancer
```

### 5. Configure Monitoring

#### Sentry Setup

```bash
# Already configured in .env.production
# Verify by triggering a test error
curl https://your-domain.com/api/v1/test-error
```

#### CloudWatch (AWS)

```bash
# Enable container insights
aws ecs update-cluster-settings \
    --cluster your-app-cluster \
    --settings name=containerInsights,value=enabled
```

### 6. Set Up Backups

#### Database Backups

```bash
# AWS RDS - Enable automated backups
aws rds modify-db-instance \
    --db-instance-identifier your-app-db \
    --backup-retention-period 30 \
    --preferred-backup-window "03:00-04:00"

# Manual backup script (add to cron)
# See scripts/backup_db.sh
```

#### File Storage Backups

```bash
# S3 versioning
aws s3api put-bucket-versioning \
    --bucket your-production-bucket \
    --versioning-configuration Status=Enabled

# S3 lifecycle policy for old versions
aws s3api put-bucket-lifecycle-configuration \
    --bucket your-production-bucket \
    --lifecycle-configuration file://s3-lifecycle.json
```

---

## Monitoring & Maintenance

### Health Checks

```bash
# Application health
curl https://your-domain.com/api/v1/health

# Database health
curl https://your-domain.com/api/v1/health/db

# Detailed system status (admin only)
curl -H "Authorization: Bearer ADMIN_TOKEN" \
     https://your-domain.com/api/v1/health/detailed
```

### Log Monitoring

```bash
# Docker Compose
docker compose -f docker-compose.prod.yml logs -f backend

# AWS CloudWatch
aws logs tail /ecs/your-app-backend --follow

# Download logs
aws logs get-log-events \
    --log-group-name /ecs/your-app-backend \
    --log-stream-name your-stream
```

### Performance Monitoring

- **Sentry**: https://sentry.io/organizations/your-org/
- **AWS CloudWatch**: https://console.aws.amazon.com/cloudwatch/
- **DataDog**: https://app.datadoghq.com/

---

## Scaling

### Vertical Scaling (Increase Resources)

```bash
# Docker Compose - Upgrade server
# AWS ECS - Change task definition
aws ecs register-task-definition \
    --family your-app-task \
    --cpu 1024 \
    --memory 2048
```

### Horizontal Scaling (More Instances)

```bash
# Docker Compose - Use Docker Swarm or migrate to K8s
# AWS ECS - Increase desired count
aws ecs update-service \
    --cluster your-app-cluster \
    --service your-app-service \
    --desired-count 5
```

### Auto-Scaling

```bash
# AWS ECS - Set up auto-scaling
aws application-autoscaling register-scalable-target \
    --service-namespace ecs \
    --resource-id service/your-app-cluster/your-app-service \
    --scalable-dimension ecs:service:DesiredCount \
    --min-capacity 2 \
    --max-capacity 10

aws application-autoscaling put-scaling-policy \
    --policy-name cpu-scaling \
    --service-namespace ecs \
    --resource-id service/your-app-cluster/your-app-service \
    --scalable-dimension ecs:service:DesiredCount \
    --policy-type TargetTrackingScaling \
    --target-tracking-scaling-policy-configuration file://scaling-policy.json
```

---

## Troubleshooting

### Application Won't Start

```bash
# Check logs
docker compose -f docker-compose.prod.yml logs backend

# Common issues:
# 1. Database connection failed - Check POSTGRES_SERVER
# 2. Redis connection failed - Check REDIS_HOST
# 3. Missing environment variables - Check .env.production
```

### High Memory Usage

```bash
# Check container stats
docker stats

# Increase memory limit in docker-compose.prod.yml
services:
  backend:
    deploy:
      resources:
        limits:
          memory: 2G
```

### Slow API Responses

```bash
# Check database queries
# Enable query logging in PostgreSQL
# Add indexes to frequently queried columns
# Implement caching with Redis
```

### Database Connection Pool Exhausted

```bash
# Increase pool size in .env.production
DB_POOL_SIZE=50
DB_MAX_OVERFLOW=20
```

---

## Security Hardening

### 1. Firewall Configuration

```bash
# Allow only necessary ports
sudo ufw allow 22/tcp   # SSH
sudo ufw allow 80/tcp   # HTTP
sudo ufw allow 443/tcp  # HTTPS
sudo ufw enable
```

### 2. Fail2Ban (Brute Force Protection)

```bash
# Install
sudo apt install fail2ban

# Configure
sudo nano /etc/fail2ban/jail.local
# Add rules for SSH, Nginx
```

### 3. Regular Updates

```bash
# System updates
sudo apt update && sudo apt upgrade -y

# Docker images
docker compose -f docker-compose.prod.yml pull
docker compose -f docker-compose.prod.yml up -d
```

### 4. Security Scanning

```bash
# Scan Docker images
docker scan your-app-backend:latest

# Dependency scanning
pip-audit
safety check
```

---

## Rollback Procedure

### Quick Rollback

```bash
# Docker Compose
docker compose -f docker-compose.prod.yml down
docker compose -f docker-compose.prod.yml up -d --build

# AWS ECS
aws ecs update-service \
    --cluster your-app-cluster \
    --service your-app-service \
    --task-definition your-app-task:PREVIOUS_VERSION
```

### Database Rollback

```bash
# Downgrade one migration
docker compose -f docker-compose.prod.yml exec backend alembic downgrade -1

# Downgrade to specific version
docker compose -f docker-compose.prod.yml exec backend alembic downgrade REVISION_ID
```

---

## Cost Optimization

### 1. Use Reserved Instances (AWS)

- Save 30-70% on compute costs
- Commit to 1-3 year terms

### 2. Right-Size Resources

- Monitor actual usage
- Downgrade oversized instances
- Use auto-scaling to match demand

### 3. Use S3 Lifecycle Policies

- Move old files to Glacier
- Delete temporary files automatically

### 4. Enable Compression

- Gzip responses
- Compress static assets
- Use WebP for images

---

## Support & Maintenance

### Regular Tasks

- **Daily**: Check error logs, monitor performance
- **Weekly**: Review security alerts, check backups
- **Monthly**: Update dependencies, review costs
- **Quarterly**: Security audit, performance optimization

### Emergency Contacts

- **DevOps**: devops@yourdomain.com
- **Security**: security@yourdomain.com
- **On-Call**: +1-XXX-XXX-XXXX

---

## Additional Resources

- **API Documentation**: https://your-domain.com/docs
- **Status Page**: https://status.yourdomain.com
- **Support Portal**: https://support.yourdomain.com
- **Developer Docs**: https://docs.yourdomain.com

---

## Success Criteria

✅ Application accessible at https://your-domain.com
✅ Health checks passing
✅ SSL certificate valid
✅ Database backups running
✅ Monitoring alerts configured
✅ Error rate < 1%
✅ Response time < 200ms (p95)
✅ Uptime > 99.9%

---

**Congratulations! Your SaaS application is now in production! 🎉**
