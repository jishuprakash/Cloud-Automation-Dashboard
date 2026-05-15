#!/usr/bin/env bash
set -euo pipefail

# Local development dependency installer (Linux/macOS/WSL).
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"

echo "=== Installing local development dependencies ==="

# Python backend
if command -v python3 &>/dev/null; then
  cd "${PROJECT_ROOT}/backend"
  python3 -m venv venv
  source venv/bin/activate
  pip install --upgrade pip
  pip install -r requirements.txt
  mkdir -p data
  echo "Backend virtualenv ready: backend/venv"
else
  echo "WARNING: python3 not found. Install Python 3.12+."
fi

# Node frontend
if command -v npm &>/dev/null; then
  cd "${PROJECT_ROOT}/frontend"
  npm install
  echo "Frontend dependencies installed."
else
  echo "WARNING: npm not found. Install Node.js 20+."
fi

# Environment file
cd "${PROJECT_ROOT}"
if [ ! -f ".env" ]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi

echo ""
echo "Local setup complete. See docs/SETUP.md for next steps."
