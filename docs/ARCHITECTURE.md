# Architecture

## High-level diagram

```mermaid
flowchart TB
    subgraph Client
        Browser[Browser / API Clients]
    end

    subgraph EC2["AWS EC2 (Ubuntu)"]
        subgraph Docker
            Nginx[Nginx :80]
            FE[Frontend React :80]
            BE[Flask API Gunicorn :5000]
            DB[(SQLite Volume)]
        end
    end

    subgraph CICD["GitHub Actions"]
        CI[CI Pipeline]
        CD[Deploy Pipeline]
    end

    Browser --> Nginx
    Nginx -->|/api/* /health /metrics| BE
    Nginx -->|/| FE
    BE --> DB
    CI -->|test & build| Docker
    CD -->|rsync + SSH| EC2
```

## Component responsibilities

### Frontend (React + Vite)

- Dashboard for deployments and infrastructure resources
- Calls REST API via Nginx proxy (`/api/v1`)
- Static assets served by Nginx in production

### Backend (Flask)

- **Application factory** (`create_app`) for testability
- **Blueprints**: health, deployments, infrastructure, automation, metrics
- **Services layer**: business logic separated from routes
- **SQLAlchemy models**: `Deployment`, `InfrastructureResource`
- **Structured logging** via `structlog` (JSON)
- **Prometheus** `/metrics` endpoint
- **Gunicorn** WSGI server in production (4 workers)

### Nginx

- Reverse proxy on port 80
- Routes `/api`, `/health`, `/ready`, `/metrics` → backend
- Routes `/` → frontend container

### Docker Compose

| Service | Role |
|---------|------|
| `backend` | Flask API + persistent SQLite volume |
| `frontend` | Built React app in Nginx |
| `nginx` | Edge proxy combining both |

### CI/CD

- **ci.yml**: Python tests, frontend build, Docker image build
- **deploy.yml**: rsync to EC2, run deploy script, verify health

## Data flow — provision stack

1. Client `POST /api/v1/automation/provision` with `X-API-Key`
2. `InfrastructureService` creates EC2/RDS/S3 resource records
3. `DeploymentService` creates and completes deployment record
4. Structured logs emitted; metrics available at `/metrics`
5. Dashboard polls `/api/v1/automation/status`

## Security practices

- Environment-based secrets (`SECRET_KEY`, `API_KEY`)
- API key required for mutating endpoints when `API_KEY` is set
- Non-root containers where possible
- CORS restricted via `CORS_ORIGINS`
- No secrets committed (`.env` gitignored)

## Observability

| Signal | Endpoint |
|--------|----------|
| Liveness | `GET /health` |
| Readiness | `GET /ready` |
| Metrics | `GET /metrics` (Prometheus) |
| Logs | JSON to stdout (Docker logs) |

## Scalability notes

- Stateless API behind Nginx → horizontal scaling with multiple backend replicas
- Swap `DATABASE_URL` to PostgreSQL for production persistence
- Enable `REDIS_ENABLED=true` for caching layer
- Use ALB + Auto Scaling Group for multi-instance EC2

## Folder structure

```
cloud-automation-platform/
├── .github/workflows/     # CI/CD
├── backend/app/           # Flask application
│   ├── routes/
│   ├── services/
│   ├── models/
│   └── utils/
├── frontend/src/          # React UI
├── nginx/                 # Edge proxy config
├── scripts/               # Deploy & health automation
├── docs/                  # Documentation
├── docker-compose.yml
└── docker-compose.prod.yml
```
