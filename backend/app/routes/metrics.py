"""Prometheus metrics endpoint."""
from flask import Blueprint, Response, current_app

metrics_bp = Blueprint("metrics", __name__)


@metrics_bp.route("/metrics", methods=["GET"])
def prometheus_metrics():
    """Expose Prometheus metrics when enabled."""
    if not current_app.config.get("METRICS_ENABLED", True):
        return Response("Metrics disabled", status=404)

    try:
        from prometheus_client import CONTENT_TYPE_LATEST, generate_latest

        return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)
    except ImportError:
        return Response("# metrics unavailable\n", mimetype="text/plain")
