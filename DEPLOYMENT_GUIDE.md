# Deployment Guide - Contact Center AI Platform

## Overview

This guide covers deployment options for the Contact Center AI Platform, from development to production environments.

---

## Table of Contents

1. [Development Deployment](#development-deployment)
2. [Docker Deployment](#docker-deployment)
3. [Production Deployment](#production-deployment)
4. [Environment Configuration](#environment-configuration)
5. [Database Migration](#database-migration)
6. [Monitoring & Logging](#monitoring--logging)
7. [Troubleshooting](#troubleshooting)

---

## Development Deployment

### Prerequisites

- Python 3.9+
- Node.js 18+
- Git

### Quick Start

```bash
# Clone repository
git clone <repository-url>
cd Contact-Center-AI-Demo

# Run automated setup
./setup.sh

# Start backend (Terminal 1)
./start-backend.sh

# Start frontend (Terminal 2)
./start-frontend.sh
```

**Access Points:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

---

## Docker Deployment

### Prerequisites

- Docker 20.10+
- Docker Compose 2.0+

### Quick Deployment

```bash
# Start all services
./deploy.sh up

# View logs
./deploy.sh logs

# Stop services
./deploy.sh down
```

### Manual Docker Commands

```bash
# Build images
docker-compose build

# Start services in detached mode
docker-compose up -d

# View running services
docker-compose ps

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Complete cleanup
docker-compose down -v
docker system prune -af
```

### Docker Environment Variables

Create `.env` file in project root:

```bash
# Backend
DATABASE_URL=sqlite:///./data/contactcenter.db
CORS_ORIGINS=http://localhost:3000
SECRET_KEY=your-secret-key

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
```

---

## Production Deployment

### Architecture Options

#### 1. Cloud Platform Deployment (AWS/Azure/GCP)

**AWS Deployment:**

```bash
# Using AWS ECS with Fargate

# 1. Build and push images to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker build -f Dockerfile.backend -t contact-center-backend .
docker tag contact-center-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/contact-center-backend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/contact-center-backend:latest

docker build -f Dockerfile.frontend -t contact-center-frontend .
docker tag contact-center-frontend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/contact-center-frontend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/contact-center-frontend:latest

# 2. Create ECS task definition
# 3. Create ECS service
# 4. Configure Application Load Balancer
# 5. Set up RDS for PostgreSQL
```

**Azure Deployment:**

```bash
# Using Azure Container Apps

# 1. Create Azure Container Registry
az acr create --resource-group contact-center-rg --name contactcenteracr --sku Basic

# 2. Build and push images
az acr build --registry contactcenteracr --image contact-center-backend:latest -f Dockerfile.backend .
az acr build --registry contactcenteracr --image contact-center-frontend:latest -f Dockerfile.frontend .

# 3. Create Container Apps environment
az containerapp env create --name contact-center-env --resource-group contact-center-rg

# 4. Deploy container apps
az containerapp create \
  --name backend \
  --resource-group contact-center-rg \
  --environment contact-center-env \
  --image contactcenteracr.azurecr.io/contact-center-backend:latest \
  --target-port 8000 \
  --ingress external
```

#### 2. Kubernetes Deployment

```bash
# Create namespace
kubectl create namespace contact-center

# Apply configurations
kubectl apply -f k8s/backend-deployment.yaml
kubectl apply -f k8s/frontend-deployment.yaml
kubectl apply -f k8s/service.yaml
kubectl apply -f k8s/ingress.yaml

# Check status
kubectl get pods -n contact-center
kubectl get services -n contact-center
```

#### 3. Traditional Server Deployment

```bash
# Using systemd on Ubuntu/Debian

# Backend service
sudo cp deployment/systemd/contact-center-backend.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable contact-center-backend
sudo systemctl start contact-center-backend

# Frontend service
sudo cp deployment/systemd/contact-center-frontend.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable contact-center-frontend
sudo systemctl start contact-center-frontend

# NGINX reverse proxy
sudo cp deployment/nginx/contact-center.conf /etc/nginx/sites-available/
sudo ln -s /etc/nginx/sites-available/contact-center.conf /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## Environment Configuration

### Production Environment Variables

#### Backend (.env)

```bash
# Application
ENVIRONMENT=production
DEBUG=false
HOST=0.0.0.0
PORT=8000
WORKERS=4

# Database - PostgreSQL for production
DATABASE_URL=postgresql://user:password@postgres-host:5432/contactcenter

# Security
SECRET_KEY=<generate-secure-key>
JWT_SECRET_KEY=<generate-secure-key>
CORS_ORIGINS=https://app.contactcenter.com,https://www.contactcenter.com

# AI Services
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
AZURE_SPEECH_KEY=...
AZURE_SPEECH_REGION=eastus

# Cache - Redis for production
CACHE_TYPE=redis
REDIS_HOST=redis-host
REDIS_PORT=6379
REDIS_PASSWORD=<redis-password>

# Storage - S3 for production
STORAGE_TYPE=s3
AWS_S3_BUCKET=contact-center-prod
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...

# Monitoring
SENTRY_DSN=https://...@sentry.io/...
LOG_LEVEL=INFO
```

#### Frontend (.env.local)

```bash
NEXT_PUBLIC_ENVIRONMENT=production
NEXT_PUBLIC_API_URL=https://api.contactcenter.com
NEXT_PUBLIC_WS_URL=wss://api.contactcenter.com

NEXTAUTH_URL=https://app.contactcenter.com
NEXTAUTH_SECRET=<generate-secure-key>

# Analytics
NEXT_PUBLIC_GOOGLE_ANALYTICS_ID=G-...
NEXT_PUBLIC_SENTRY_DSN=https://...@sentry.io/...
```

### Security Best Practices

```bash
# Generate secure keys
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Store secrets in environment variables or secret management services
# AWS: AWS Secrets Manager
# Azure: Azure Key Vault
# GCP: Google Secret Manager

# Never commit .env files to version control
echo ".env" >> .gitignore
echo ".env.local" >> .gitignore
```

---

## Database Migration

### SQLite to PostgreSQL Migration

```bash
# 1. Export data from SQLite
python scripts/export_sqlite.py

# 2. Update DATABASE_URL in .env
DATABASE_URL=postgresql://user:password@host:5432/contactcenter

# 3. Create tables in PostgreSQL
python -c "from database import create_tables; create_tables()"

# 4. Import data to PostgreSQL
python scripts/import_to_postgres.py
```

### Database Backups

```bash
# PostgreSQL backup
pg_dump -h host -U user contactcenter > backup_$(date +%Y%m%d).sql

# Automated backup script (add to cron)
0 2 * * * /path/to/backup-script.sh
```

---

## Monitoring & Logging

### Application Monitoring

```bash
# Prometheus metrics endpoint
http://localhost:9090/metrics

# Grafana dashboards
http://localhost:3001

# Health checks
curl http://localhost:8000/health
```

### Log Aggregation

```bash
# Using ELK Stack (Elasticsearch, Logstash, Kibana)

# Filebeat configuration for log shipping
filebeat.inputs:
  - type: log
    paths:
      - /app/logs/*.log

output.elasticsearch:
  hosts: ["elasticsearch:9200"]
```

### Error Tracking

```bash
# Sentry integration (already configured)
# View errors at: https://sentry.io/organizations/your-org/projects/contact-center/
```

---

## Scaling Considerations

### Horizontal Scaling

```bash
# Docker Swarm
docker service scale contact-center-backend=5

# Kubernetes
kubectl scale deployment backend --replicas=5 -n contact-center

# Load balancing with NGINX
upstream backend {
    server backend-1:8000;
    server backend-2:8000;
    server backend-3:8000;
}
```

### Database Scaling

```bash
# PostgreSQL read replicas
# Primary: Write operations
# Replicas: Read operations

# Connection pooling with PgBouncer
max_client_conn = 1000
default_pool_size = 25
```

### Caching Strategy

```bash
# Redis cluster for distributed caching
redis-cli --cluster create \
  redis-1:6379 redis-2:6379 redis-3:6379 \
  --cluster-replicas 1
```

---

## SSL/TLS Configuration

### Let's Encrypt with Certbot

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d contactcenter.com -d www.contactcenter.com

# Auto-renewal (already set up by Certbot)
sudo certbot renew --dry-run
```

### NGINX SSL Configuration

```nginx
server {
    listen 443 ssl http2;
    server_name contactcenter.com;

    ssl_certificate /etc/letsencrypt/live/contactcenter.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/contactcenter.com/privkey.pem;

    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;

    # ... rest of configuration
}
```

---

## Troubleshooting

### Common Issues

#### Backend Won't Start

```bash
# Check logs
docker-compose logs backend

# Common fixes:
# 1. Database connection issues
docker-compose exec backend python -c "from database import engine; engine.connect()"

# 2. Missing environment variables
docker-compose exec backend env | grep DATABASE_URL

# 3. Port already in use
lsof -i :8000
```

#### Frontend Build Errors

```bash
# Clear cache and rebuild
cd frontend
rm -rf .next node_modules
npm install
npm run build
```

#### WebSocket Connection Issues

```bash
# Check NGINX WebSocket configuration
location /api/interactions/ws {
    proxy_pass http://backend;
    proxy_http_version 1.1;
    proxy_set_header Upgrade $http_upgrade;
    proxy_set_header Connection "upgrade";
}
```

### Performance Optimization

```bash
# Database query optimization
# Enable query logging
LOG_LEVEL=DEBUG

# Monitor slow queries
# Add indexes where needed

# Backend optimization
# Increase workers
WORKERS=8

# Frontend optimization
npm run build  # Production build with optimizations
```

---

## Rollback Procedure

```bash
# Docker rollback
docker-compose down
git checkout <previous-version>
docker-compose up -d

# Kubernetes rollback
kubectl rollout undo deployment/backend -n contact-center
kubectl rollout undo deployment/frontend -n contact-center
```

---

## Support & Maintenance

### Regular Maintenance Tasks

- [ ] Weekly: Review error logs and metrics
- [ ] Weekly: Database backups verification
- [ ] Monthly: Security updates
- [ ] Monthly: Performance review
- [ ] Quarterly: Capacity planning review

### Support Contacts

- Technical Issues: support@contactcenter.ai
- Security Issues: security@contactcenter.ai
- Documentation: https://docs.contactcenter.ai

---

## Appendix

### Useful Commands

```bash
# View all running containers
docker ps

# Access container shell
docker-compose exec backend bash

# View database
docker-compose exec postgres psql -U contactcenter

# View Redis data
docker-compose exec redis redis-cli

# Restart specific service
docker-compose restart backend

# View resource usage
docker stats
```

### Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Next.js Documentation](https://nextjs.org/docs)
- [Docker Documentation](https://docs.docker.com/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
