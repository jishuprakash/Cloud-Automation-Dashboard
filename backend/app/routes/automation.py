"""Cloud automation workflow endpoints."""
from flask import Blueprint, jsonify, request

from app.services.deployment_service import DeploymentService
from app.services.infrastructure_service import InfrastructureService
from app.utils.auth import require_api_key
from app.utils.logging_config import get_logger

logger = get_logger(__name__)
automation_bp = Blueprint("automation", __name__)


@automation_bp.route("/automation/provision", methods=["POST"])
@require_api_key
def provision_stack():
    """Simulate infrastructure provisioning workflow."""
    payload = request.get_json(silent=True) or {}
    stack_name = payload.get("stack_name", "default-stack")
    region = payload.get("region", "us-east-1")

    resources = []
    for rtype, rname in [
        ("ec2", f"{stack_name}-web"),
        ("rds", f"{stack_name}-db"),
        ("s3", f"{stack_name}-assets"),
    ]:
        resource = InfrastructureService.create_resource(
            name=rname,
            resource_type=rtype,
            provider="aws",
            region=region,
            metadata={"stack": stack_name, "automated": True},
        )
        resources.append(resource.to_dict())

    deployment = DeploymentService.create_deployment(
        name=f"provision-{stack_name}",
        environment=payload.get("environment", "production"),
        version=payload.get("version"),
        triggered_by=payload.get("triggered_by", "automation-api"),
    )
    DeploymentService.update_status(
        deployment.id,
        "success",
        logs=f"Provisioned {len(resources)} resources in {region}",
    )

    logger.info("stack_provisioned", stack=stack_name, region=region)
    return (
        jsonify(
            {
                "stack_name": stack_name,
                "region": region,
                "resources": resources,
                "deployment": deployment.to_dict(),
            }
        ),
        201,
    )


@automation_bp.route("/automation/status", methods=["GET"])
def automation_status():
    """Dashboard summary for automation platform."""
    deployments = DeploymentService.list_deployments(limit=10)
    resources = InfrastructureService.list_resources(limit=10)
    return jsonify(
        {
            "recent_deployments": [d.to_dict() for d in deployments],
            "recent_resources": [r.to_dict() for r in resources],
            "deployment_count": len(deployments),
            "resource_count": len(resources),
        }
    )
