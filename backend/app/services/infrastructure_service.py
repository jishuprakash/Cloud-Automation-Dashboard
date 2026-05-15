"""Infrastructure resource business logic."""
import json

from app.extensions import db
from app.models.infrastructure import InfrastructureResource
from app.utils.logging_config import get_logger

logger = get_logger(__name__)


class InfrastructureService:
    """Manage infrastructure resource records."""

    @staticmethod
    def list_resources(
        provider: str | None = None,
        resource_type: str | None = None,
        limit: int = 100,
    ):
        query = InfrastructureResource.query.order_by(
            InfrastructureResource.created_at.desc()
        )
        if provider:
            query = query.filter_by(provider=provider)
        if resource_type:
            query = query.filter_by(resource_type=resource_type)
        return query.limit(limit).all()

    @staticmethod
    def get_resource(resource_id: int):
        return InfrastructureResource.query.get(resource_id)

    @staticmethod
    def create_resource(
        name: str,
        resource_type: str,
        provider: str = "aws",
        region: str | None = None,
        metadata: dict | None = None,
    ) -> InfrastructureResource:
        resource = InfrastructureResource(
            name=name,
            resource_type=resource_type,
            provider=provider,
            region=region,
            metadata_json=json.dumps(metadata or {}),
            status="active",
        )
        db.session.add(resource)
        db.session.commit()
        logger.info(
            "resource_created",
            resource_id=resource.id,
            name=name,
            resource_type=resource_type,
        )
        return resource

    @staticmethod
    def update_status(resource_id: int, status: str) -> InfrastructureResource | None:
        resource = InfrastructureResource.query.get(resource_id)
        if not resource:
            return None
        resource.status = status
        db.session.commit()
        return resource

    @staticmethod
    def delete_resource(resource_id: int) -> bool:
        resource = InfrastructureResource.query.get(resource_id)
        if not resource:
            return False
        db.session.delete(resource)
        db.session.commit()
        return True
