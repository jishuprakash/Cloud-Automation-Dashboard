"""Health and readiness checks."""
import os
import platform
import time

from flask import current_app

from app.extensions import db, get_redis


class HealthService:
    """System health diagnostics."""

    _start_time = time.time()

    @classmethod
    def get_health(cls) -> dict:
        return {
            "status": "healthy",
            "service": current_app.config.get("APP_NAME", "cloud-automation"),
            "environment": current_app.config.get("ENV", "development"),
            "uptime_seconds": round(time.time() - cls._start_time, 2),
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }

    @classmethod
    def get_readiness(cls) -> dict:
        checks = {"database": False, "redis": "disabled"}

        try:
            from sqlalchemy import text

            db.session.execute(text("SELECT 1"))
            checks["database"] = True
        except Exception:
            checks["database"] = False

        if current_app.config.get("REDIS_ENABLED"):
            redis_client = get_redis()
            if redis_client:
                try:
                    redis_client.ping()
                    checks["redis"] = True
                except Exception:
                    checks["redis"] = False
            else:
                checks["redis"] = False

        ready = checks["database"] and checks["redis"] is not False
        return {
            "status": "ready" if ready else "not_ready",
            "checks": checks,
        }

    @classmethod
    def get_system_info(cls) -> dict:
        return {
            "hostname": platform.node(),
            "platform": platform.platform(),
            "python_version": platform.python_version(),
            "pid": os.getpid(),
        }
