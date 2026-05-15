#!/usr/bin/env bash
set -euo pipefail

# Deploy application on EC2 (run on server or via SSH from CI).
# Usage: bash scripts/deploy-aws.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
DEPLOY_PATH="${DEPLOY_PATH:-/opt/cloud-automation}"

cd "${PROJECT_ROOT}"

echo "=== Deploying Cloud Automation Platform ==="
echo "Project root: ${PROJECT_ROOT}"
echo "Deploy path: ${DEPLOY_PATH}"

if [ ! -f ".env" ]; then
  echo "ERROR: .env file not found. Copy .env.example to .env and configure."
  exit 1
fi

mkdir -p "${DEPLOY_PATH}/data"

echo "Building and starting containers..."
docker compose -f docker-compose.prod.yml pull 2>/dev/null || true
docker compose -f docker-compose.prod.yml build --no-cache
docker compose -f docker-compose.prod.yml down || true
docker compose -f docker-compose.prod.yml up -d

echo "Waiting for services to become healthy..."
sleep 15

BASE_URL="${BASE_URL:-http://localhost}"
export BASE_URL
bash "${SCRIPT_DIR}/health-check.sh"

echo ""
echo "Deployment completed successfully."
docker compose -f docker-compose.prod.yml ps
