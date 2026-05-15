"""Deployment model."""
from datetime import datetime, timezone

from app.extensions import db


class Deployment(db.Model):
    """Records deployment pipeline runs."""

    __tablename__ = "deployments"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)
    environment = db.Column(db.String(32), nullable=False, default="staging")
    status = db.Column(db.String(32), nullable=False, default="pending")
    version = db.Column(db.String(64), nullable=True)
    triggered_by = db.Column(db.String(128), nullable=True)
    logs = db.Column(db.Text, nullable=True)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "environment": self.environment,
            "status": self.status,
            "version": self.version,
            "triggered_by": self.triggered_by,
            "logs": self.logs,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
