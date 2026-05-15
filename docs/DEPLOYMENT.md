# Deployment Guide

## Overview

Deployment flow:

1. Push to `main` triggers GitHub Actions
2. CI runs tests and builds Docker images
3. Deploy workflow syncs code to EC2 via `rsync`
4. `scripts/deploy-aws.sh` builds and starts `docker-compose.prod.yml`
5. Health checks verify `/health`, `/ready`, and API

## AWS EC2 manual deployment

### Step 1 — Launch EC2

- AMI: Ubuntu 22.04 LTS
- Instance type: t3.small or larger
- Security group: allow inbound TCP 22, 80, 443
- Attach or create a key pair for SSH

### Step 2 — Initial server setup

```bash
ssh -i your-key.pem ubuntu@YOUR_EC2_IP
git clone https://github.com/YOUR_USERNAME/cloud-automation-platform.git /opt/cloud-automation
cd /opt/cloud-automation
sudo bash scripts/setup-ec2.sh
```

Log out and back in so Docker group membership applies.

### Step 3 — Configure production environment

```bash
cd /opt/cloud-automation
cp .env.example .env
nano .env
```

Set:

```
APP_ENV=production
FLASK_DEBUG=0
SECRET_KEY=<strong-random-key>
API_KEY=<your-api-key>
DATABASE_URL=sqlite:////app/data/app.db
CORS_ORIGINS=http://YOUR_EC2_IP
```

### Step 4 — Deploy

```bash
chmod +x scripts/*.sh
bash scripts/deploy-aws.sh
```

### Step 5 — Verify

```bash
curl http://localhost/health
curl http://YOUR_EC2_IP/health
```

## Automated deployment (GitHub Actions)

On every push to `main`, the `Deploy to AWS EC2` workflow:

1. Checks out code
2. Writes SSH key from `EC2_SSH_KEY` secret
3. `rsync`s project to `DEPLOY_PATH` on EC2
4. SSH runs `scripts/deploy-aws.sh`
5. Curl verifies health from GitHub runner

Trigger manually: Actions → Deploy to AWS EC2 → Run workflow.

## Deployment commands reference

```bash
# Production stack on server
docker compose -f docker-compose.prod.yml up -d --build

# View logs
docker compose -f docker-compose.prod.yml logs -f

# Restart services
docker compose -f docker-compose.prod.yml restart

# Stop
docker compose -f docker-compose.prod.yml down

# Health check
BASE_URL=http://localhost bash scripts/health-check.sh
```

## Rollback

```bash
cd /opt/cloud-automation
git checkout <previous-commit>
bash scripts/deploy-aws.sh
```

## SSL (optional)

Place certificates on the host and extend `nginx/nginx.conf` with a `listen 443 ssl` server block, or terminate TLS at an AWS Application Load Balancer.
