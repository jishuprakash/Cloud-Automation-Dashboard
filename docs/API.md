# API Documentation

Base URL: `http://localhost:5000` (development) or `http://YOUR_HOST/api/v1` (via Nginx, paths below include prefix where noted).

## Authentication

Protected routes require header when `API_KEY` is configured:

```
X-API-Key: your-api-key
```

## Health & observability

### GET /health

Liveness probe. No authentication.

**Response 200**

```json
{
  "status": "healthy",
  "service": "Cloud Automation Platform",
  "environment": "development",
  "uptime_seconds": 42.5,
  "timestamp": "2026-05-16T12:00:00Z"
}
```

### GET /ready

Readiness probe. Returns 503 if database check fails.

**Response 200**

```json
{
  "status": "ready",
  "checks": {
    "database": true,
    "redis": "disabled"
  }
}
```

### GET /metrics

Prometheus exposition format.

### GET /api/v1/system

Host and Python platform information.

---

## Automation

### GET /api/v1/automation/status

Dashboard summary of recent deployments and resources.

**Response 200**

```json
{
  "recent_deployments": [],
  "recent_resources": [],
  "deployment_count": 0,
  "resource_count": 0
}
```

### POST /api/v1/automation/provision

Provision a simulated AWS stack (creates infrastructure records + deployment).

**Headers:** `X-API-Key` (if configured), `Content-Type: application/json`

**Body**

```json
{
  "stack_name": "demo-stack",
  "region": "us-east-1",
  "environment": "production",
  "version": "1.0.0",
  "triggered_by": "ci-pipeline"
}
```

**Response 201**

```json
{
  "stack_name": "demo-stack",
  "region": "us-east-1",
  "resources": [
    {
      "id": 1,
      "name": "demo-stack-web",
      "resource_type": "ec2",
      "provider": "aws",
      "region": "us-east-1",
      "status": "active",
      "metadata": { "stack": "demo-stack", "automated": true }
    }
  ],
  "deployment": { "id": 1, "name": "provision-demo-stack", "status": "success" }
}
```

---

## Deployments

### GET /api/v1/deployments

Query params: `environment`, `limit` (max 100).

### GET /api/v1/deployments/{id}

### POST /api/v1/deployments

**Body:** `{ "name": "release-1.2", "environment": "staging", "version": "1.2.0", "triggered_by": "github-actions" }`

### PATCH /api/v1/deployments/{id}

**Body:** `{ "status": "success", "logs": "Deploy completed" }`

### DELETE /api/v1/deployments/{id}

---

## Infrastructure

### GET /api/v1/infrastructure

Query params: `provider`, `type`, `limit`.

### GET /api/v1/infrastructure/{id}

### POST /api/v1/infrastructure

**Body**

```json
{
  "name": "prod-web-01",
  "resource_type": "ec2",
  "provider": "aws",
  "region": "us-east-1",
  "metadata": { "instance_type": "t3.small" }
}
```

### PATCH /api/v1/infrastructure/{id}

**Body:** `{ "status": "terminated" }`

### DELETE /api/v1/infrastructure/{id}

---

## Error responses

```json
{
  "error": "Bad Request",
  "message": "Field 'name' is required.",
  "status_code": 400
}
```

| Code | Meaning |
|------|---------|
| 400 | Invalid request body |
| 401 | Missing/invalid API key |
| 404 | Resource not found |
| 500 | Server error |
| 503 | Not ready (readiness probe) |

## Example curl commands

```bash
# Health
curl http://localhost:5000/health

# Status
curl http://localhost:5000/api/v1/automation/status

# Provision (with API key)
curl -X POST http://localhost:5000/api/v1/automation/provision \
  -H "Content-Type: application/json" \
  -H "X-API-Key: your-api-key" \
  -d '{"stack_name":"prod","region":"us-east-1"}'
```
