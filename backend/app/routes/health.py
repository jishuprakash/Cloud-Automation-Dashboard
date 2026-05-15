"""Health check endpoints."""
from flask import Blueprint, jsonify

from app.services.health_service import HealthService

health_bp = Blueprint("health", __name__)


@health_bp.route("/health", methods=["GET"])
def health():
    """Liveness probe."""
    return jsonify(HealthService.get_health()), 200


@health_bp.route("/ready", methods=["GET"])
def ready():
    """Readiness probe."""
    result = HealthService.get_readiness()
    status_code = 200 if result["status"] == "ready" else 503
    return jsonify(result), status_code


@health_bp.route("/api/v1/system", methods=["GET"])
def system_info():
    """System information for observability."""
    return jsonify(HealthService.get_system_info()), 200
