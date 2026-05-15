"""Deployment business logic."""
from datetime import datetime, timezone

from app.extensions import db
from app.models.deployment import Deployment
from app.utils.logging_config import get_logger

logger = get_logger(__name__)


class DeploymentService:
    """Manage deployment records."""

    @staticmethod
    def list_deployments(environment: str | None = None, limit: int = 50):
        query = Deployment.query.order_by(Deployment.created_at.desc())
        if environment:
            query = query.filter_by(environment=environment)
        return query.limit(limit).all()

    @staticmethod
    def get_deployment(deployment_id: int):
        return Deployment.query.get(deployment_id)

    @staticmethod
    def create_deployment(
        name: str,
        environment: str = "staging",
        version: str | None = None,
        triggered_by: str | None = None,
    ) -> Deployment:
        deployment = Deployment(
            name=name,
            environment=environment,
            version=version,
            triggered_by=triggered_by,
            status="pending",
        )
        db.session.add(deployment)
        db.session.commit()
        logger.info(
            "deployment_created",
            deployment_id=deployment.id,
            name=name,
            environment=environment,
        )
        return deployment

    @staticmethod
    def update_status(
        deployment_id: int,
        status: str,
        logs: str | None = None,
    ) -> Deployment | None:
        deployment = Deployment.query.get(deployment_id)
        if not deployment:
            return None

        deployment.status = status
        deployment.updated_at = datetime.now(timezone.utc)
        if logs:
            deployment.logs = logs
        db.session.commit()
        logger.info(
            "deployment_updated",
            deployment_id=deployment_id,
            status=status,
        )
        return deployment

    @staticmethod
    def delete_deployment(deployment_id: int) -> bool:
        deployment = Deployment.query.get(deployment_id)
        if not deployment:
            return False
        db.session.delete(deployment)
        db.session.commit()
        return True
