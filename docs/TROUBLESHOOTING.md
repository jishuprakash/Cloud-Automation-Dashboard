# Troubleshooting Guide

## Backend won't start

**Symptom:** `ModuleNotFoundError` or import errors.

**Fix:**

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

**Symptom:** Database permission error on SQLite.

**Fix:**

```bash
mkdir -p backend/data
chmod 755 backend/data
```

---

## Docker containers exit immediately

**Check logs:**

```bash
docker compose logs backend
docker compose logs frontend
docker compose logs nginx
```

**Common causes:**

- Missing `.env` — copy from `.env.example`
- Port 80/5000 already in use — change ports in `docker-compose.yml`
- Backend health check failing — wait 15s or increase `start_period`

**Fix port conflict (Windows):**

```powershell
netstat -ano | findstr :80
```

---

## Frontend shows "Failed to fetch"

**Cause:** Backend not running or wrong API URL.

**Fix (local dev):**

- Backend on port 5000
- `VITE_API_BASE_URL=http://localhost:5000/api/v1` in `.env`
- Restart `npm run dev`

**Fix (Docker):**

- Access via http://localhost (Nginx), not port 3000 alone for API calls
- Ensure `depends_on` health check passed for backend

---

## Health check script fails

```bash
BASE_URL=http://localhost bash scripts/health-check.sh
```

| Failure | Action |
|---------|--------|
| `/health` fails | Backend down — check `docker compose ps` |
| `/ready` fails | DB issue — check backend logs |
| `/api/v1/automation/status` fails | App not fully started — wait and retry |

---

## GitHub Actions deploy fails

**SSH connection refused**

- Verify `EC2_HOST` secret is correct public IP
- Security group allows SSH (22) from GitHub IPs or 0.0.0.0/0 (not recommended for prod)

**Permission denied (publickey)**

- `EC2_SSH_KEY` must be full private key including `-----BEGIN` lines
- User must match AMI (`ubuntu` for Ubuntu)

**rsync not found on runner**

- Ubuntu runners include rsync by default; ensure workflow uses `ubuntu-latest`

**Deploy script fails on server**

```bash
ssh ubuntu@EC2_IP
cd /opt/cloud-automation
docker compose -f docker-compose.prod.yml logs
```

---

## API returns 401 Unauthorized

Set header on protected routes:

```
X-API-Key: <value from .env API_KEY>
```

Or clear `API_KEY` in `.env` for development (not recommended for production).

---

## Nginx 502 Bad Gateway

- Backend container not healthy: `docker compose ps`
- Wrong upstream name — ensure service names match `nginx/nginx.conf` (`backend`, `frontend`)
- Restart stack: `docker compose down && docker compose up -d --build`

---

## Prometheus /metrics empty

Metrics are enabled by default. If disabled, set `METRICS_ENABLED=true` in `.env`.

---

## WSL / Windows notes

- Run Bash scripts in WSL or Git Bash
- Use `docker compose` (not `docker-compose` v1)
- Line endings: if scripts fail with `$'\r'`, run `dos2unix scripts/*.sh`

---

## Getting help

1. Collect logs: `docker compose logs > debug.log`
2. Verify env: `docker compose config`
3. Test backend directly: `curl http://localhost:5000/health`
