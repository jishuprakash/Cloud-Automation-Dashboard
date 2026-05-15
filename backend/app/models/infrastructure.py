"""Infrastructure resource model."""
from datetime import datetime, timezone

from app.extensions import db


class InfrastructureResource(db.Model):
    """Tracks cloud infrastructure resources."""

    __tablename__ = "infrastructure_resources"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    resource_type = db.Column(db.String(64), nullable=False)
    provider = db.Column(db.String(32), nullable=False, default="aws")
    region = db.Column(db.String(32), nullable=True)
    status = db.Column(db.String(32), nullable=False, default="active")
    metadata_json = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):
        import json

        metadata = {}
        if self.metadata_json:
            try:
                metadata = json.loads(self.metadata_json)
            except json.JSONDecodeError:
                metadata = {"raw": self.metadata_json}

        return {
            "id": self.id,
            "name": self.name,
            "resource_type": self.resource_type,
            "provider": self.provider,
            "region": self.region,
            "status": self.status,
            "metadata": metadata,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
