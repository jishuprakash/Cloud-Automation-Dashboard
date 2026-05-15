#!/usr/bin/env bash
set -euo pipefail

# Run once on a fresh Ubuntu EC2 instance to prepare for deployments.
# Usage: sudo bash scripts/setup-ec2.sh

echo "=== EC2 Setup: Cloud Automation Platform ==="

export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get upgrade -y

apt-get install -y \
  apt-transport-https \
  ca-certificates \
  curl \
  git \
  unzip \
  jq

# Docker
if ! command -v docker &>/dev/null; then
  curl -fsSL https://get.docker.com | sh
  systemctl enable docker
  systemctl start docker
fi

# Docker Compose plugin
if ! docker compose version &>/dev/null; then
  apt-get install -y docker-compose-plugin
fi

# Deploy user permissions
DEPLOY_USER="${SUDO_USER:-ubuntu}"
usermod -aG docker "${DEPLOY_USER}"

# Application directory
DEPLOY_PATH="${DEPLOY_PATH:-/opt/cloud-automation}"
mkdir -p "${DEPLOY_PATH}"
chown -R "${DEPLOY_USER}:${DEPLOY_USER}" "${DEPLOY_PATH}"

# Firewall (optional)
if command -v ufw &>/dev/null; then
  ufw allow 22/tcp
  ufw allow 80/tcp
  ufw allow 443/tcp
  ufw --force enable || true
fi

echo ""
echo "EC2 setup complete."
echo "Deploy path: ${DEPLOY_PATH}"
echo "Log out and back in for Docker group membership, then run deploy-aws.sh"
