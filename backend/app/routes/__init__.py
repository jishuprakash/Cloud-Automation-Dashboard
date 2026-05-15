"""Route blueprints registration."""
from app.routes.health import health_bp
from app.routes.deployments import deployments_bp
from app.routes.infrastructure import infrastructure_bp
from app.routes.metrics import metrics_bp
from app.routes.automation import automation_bp


def register_blueprints(app):
    """Register all API blueprints."""
    app.register_blueprint(health_bp)
    app.register_blueprint(deployments_bp, url_prefix="/api/v1")
    app.register_blueprint(infrastructure_bp, url_prefix="/api/v1")
    app.register_blueprint(metrics_bp)
    app.register_blueprint(automation_bp, url_prefix="/api/v1")
