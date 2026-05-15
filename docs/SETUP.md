# Setup Guide

## Prerequisites

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.12+ | Flask backend |
| Node.js | 20+ | React frontend |
| Docker | 24+ | Container runtime |
| Docker Compose | v2+ | Multi-container orchestration |
| Git | 2.x | Version control |

For AWS deployment you also need an EC2 instance (Ubuntu 22.04 LTS recommended) and SSH access.

## 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/cloud-automation-platform.git
cd cloud-automation-platform
```

## 2. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` and set at minimum:

- `SECRET_KEY` — long random string for production
- `API_KEY` — key for protected API routes (optional in dev)
- `VITE_API_BASE_URL` — `http://localhost:5000/api/v1` for local dev

## 3. Option A — Docker (recommended)

```bash
docker compose up -d --build
```

Access:

- Dashboard (via Nginx): http://localhost
- Frontend direct: http://localhost:3000
- Backend API: http://localhost:5000

## 4. Option B — Local development (without Docker)

### Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
mkdir -p data
export APP_ENV=development
export FLASK_APP=wsgi:app
python wsgi.py
```

Or with Flask development server:

```bash
flask --app wsgi run --host 0.0.0.0 --port 5000 --debug
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 — Vite proxies `/api` to the backend.

## 5. Verify installation

```bash
curl http://localhost:5000/health
curl http://localhost:5000/api/v1/automation/status
bash scripts/health-check.sh
```

## 6. EC2 one-time setup (AWS)

SSH into your EC2 instance and run:

```bash
sudo DEPLOY_PATH=/opt/cloud-automation bash scripts/setup-ec2.sh
```

Copy `.env` to the server at `/opt/cloud-automation/.env` with production values.

## GitHub Actions secrets (for CI/CD)

In your GitHub repository → Settings → Secrets:

| Secret | Description |
|--------|-------------|
| `EC2_HOST` | Public IP or DNS of EC2 |
| `EC2_USER` | SSH user (e.g. `ubuntu`) |
| `EC2_SSH_KEY` | Private key contents (PEM) |
| `DEPLOY_PATH` | `/opt/cloud-automation` |
