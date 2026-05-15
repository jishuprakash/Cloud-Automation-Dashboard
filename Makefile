.PHONY: help install up down logs health deploy-local

help:
	@echo "Cloud Automation Platform - Make targets"
	@echo "  make install     - Copy .env and install deps (WSL/Linux)"
	@echo "  make up          - Start all services (docker compose)"
	@echo "  make down        - Stop all services"
	@echo "  make logs        - Tail container logs"
	@echo "  make health      - Run health check script"
	@echo "  make deploy-local - Production compose locally"

install:
	cp -n .env.example .env 2>/dev/null || true
	bash scripts/install-dependencies.sh

up:
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f

health:
	bash scripts/health-check.sh

deploy-local:
	docker compose -f docker-compose.prod.yml up -d --build
	bash scripts/health-check.sh
