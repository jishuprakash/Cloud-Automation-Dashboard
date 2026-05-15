# Cloud Automation Platform

Production-ready **cloud automation and deployment orchestration** platform built with Flask, React, Docker, Nginx, GitHub Actions, and AWS EC2. Demonstrates DevOps, platform engineering, CI/CD, observability, and infrastructure automation patterns.

![Stack](https://img.shields.io/badge/AWS-EC2-orange) ![Docker](https://img.shields.io/badge/Docker-Compose-blue) ![Flask](https://img.shields.io/badge/Flask-API-green) ![CI/CD](https://img.shields.io/badge/GitHub_Actions-CI%2FCD-black)

## Features

- **Flask REST API** — deployments, infrastructure resources, automation workflows
- **React dashboard** — provision stacks, view deployments and resources
- **Docker & Docker Compose** — reproducible local and production environments
- **Nginx reverse proxy** — unified entry point on port 80
- **GitHub Actions** — CI (test/build) + CD (deploy to EC2)
- **Observability** — structured JSON logs, `/health`, `/ready`, Prometheus `/metrics`
- **Security** — environment variables, API key auth, CORS configuration

## Quick start (Docker)

```bash
git clone https://github.com/YOUR_USERNAME/cloud-automation-platform.git
cd cloud-automation-platform
cp .env.example .env
docker compose up -d --build
```

Open **http://localhost** (Nginx) or **http://localhost:3000** (frontend).

```bash
curl http://localhost/health
bash scripts/health-check.sh
```

## Project structure

```
.
├── backend/                 # Flask API (Gunicorn in production)
│   ├── app/
│   │   ├── routes/          # Blueprints
│   │   ├── services/        # Business logic
│   │   ├── models/          # SQLAlchemy models
│   │   └── utils/           # Logging, auth, errors
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                # React + Vite dashboard
│   ├── src/
│   ├── Dockerfile
│   └── nginx.conf
├── nginx/                   # Production edge proxy
├── scripts/                 # Deploy, health, EC2 setup
├── .github/workflows/       # ci.yml, deploy.yml
├── docs/                    # Detailed guides
├── docker-compose.yml
└── docker-compose.prod.yml
```

## Local development

### Backend

```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
source venv/bin/activate
pip install -r requirements.txt
mkdir -p data
export APP_ENV=development
flask --app wsgi run --host 0.0.0.0 --port 5000 --debug
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_BASE_URL=http://localhost:5000/api/v1` in `.env`.

### All-in-one (Make / Bash)

```bash
make install   # or: bash scripts/install-dependencies.sh
make up        # docker compose up -d --build
make health
```

## Deployment (AWS EC2)

1. Launch Ubuntu EC2 (ports 22, 80 open)
2. Run `sudo bash scripts/setup-ec2.sh`
3. Clone repo to `/opt/cloud-automation`, configure `.env`
4. Run `bash scripts/deploy-aws.sh`

**Automated:** Push to `main` → GitHub Actions deploys via SSH/rsync.

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for full instructions.

## GitHub Actions

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `ci.yml` | Push/PR to main | Test backend, build frontend, build Docker images |
| `deploy.yml` | Push to main | Deploy to EC2, verify health |

**Required secrets:** `EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY`, `DEPLOY_PATH`

## API overview

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness |
| GET | `/ready` | Readiness |
| GET | `/metrics` | Prometheus |
| GET | `/api/v1/automation/status` | Dashboard data |
| POST | `/api/v1/automation/provision` | Provision stack |
| GET/POST | `/api/v1/deployments` | Deployment CRUD |
| GET/POST | `/api/v1/infrastructure` | Resource CRUD |

Full reference: [docs/API.md](docs/API.md)

## Environment variables

Copy `.env.example` to `.env`. Key variables:

| Variable | Description |
|----------|-------------|
| `SECRET_KEY` | Flask secret |
| `API_KEY` | Protects mutating API routes |
| `DATABASE_URL` | SQLite or PostgreSQL |
| `CORS_ORIGINS` | Allowed frontend origins |
| `LOG_LEVEL` | INFO, DEBUG, WARNING |
| `METRICS_ENABLED` | Prometheus endpoint |

## Documentation

| Document | Description |
|----------|-------------|
| [docs/SETUP.md](docs/SETUP.md) | Installation & prerequisites |
| [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) | AWS EC2 & CI/CD deployment |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System design & diagrams |
| [docs/API.md](docs/API.md) | REST API reference |
| [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) | Common issues & fixes |

## Commands cheat sheet

```bash
# Local Docker
docker compose up -d --build
docker compose logs -f
docker compose down

# Production (on EC2)
docker compose -f docker-compose.prod.yml up -d --build
bash scripts/deploy-aws.sh
BASE_URL=http://localhost bash scripts/health-check.sh

# EC2 first-time setup
sudo bash scripts/setup-ec2.sh
```

## GitHub repository description

Use for GitHub "About" field (see `GITHUB_DESCRIPTION.txt`):

> Production-ready Cloud Automation Platform: Flask REST API, React dashboard, Docker, Nginx, GitHub Actions CI/CD, and automated AWS EC2 deployment with health checks, structured logging, and Prometheus metrics.

## Resume project summary

See [RESUME_DESCRIPTION.txt](RESUME_DESCRIPTION.txt) for ATS-optimized bullet points covering AWS, Docker, CI/CD, Flask, Linux, and platform engineering.

## License

MIT
