"""Infrastructure API routes."""
from flask import Blueprint, jsonify, request

from app.services.infrastructure_service import InfrastructureService
from app.utils.auth import require_api_key

infrastructure_bp = Blueprint("infrastructure", __name__)


@infrastructure_bp.route("/infrastructure", methods=["GET"])
def list_infrastructure():
    provider = request.args.get("provider")
    resource_type = request.args.get("type")
    limit = min(int(request.args.get("limit", 100)), 200)
    resources = InfrastructureService.list_resources(provider, resource_type, limit)
    return jsonify({"data": [r.to_dict() for r in resources], "count": len(resources)})


@infrastructure_bp.route("/infrastructure/<int:resource_id>", methods=["GET"])
def get_infrastructure(resource_id: int):
    resource = InfrastructureService.get_resource(resource_id)
    if not resource:
        return jsonify({"error": "Not Found", "message": "Resource not found."}), 404
    return jsonify(resource.to_dict())


@infrastructure_bp.route("/infrastructure", methods=["POST"])
@require_api_key
def create_infrastructure():
    payload = request.get_json(silent=True) or {}
    name = payload.get("name")
    resource_type = payload.get("resource_type")
    if not name or not resource_type:
        return (
            jsonify(
                {
                    "error": "Bad Request",
                    "message": "Fields 'name' and 'resource_type' are required.",
                }
            ),
            400,
        )

    resource = InfrastructureService.create_resource(
        name=name,
        resource_type=resource_type,
        provider=payload.get("provider", "aws"),
        region=payload.get("region"),
        metadata=payload.get("metadata"),
    )
    return jsonify(resource.to_dict()), 201


@infrastructure_bp.route("/infrastructure/<int:resource_id>", methods=["PATCH"])
@require_api_key
def update_infrastructure(resource_id: int):
    payload = request.get_json(silent=True) or {}
    status = payload.get("status")
    if not status:
        return jsonify({"error": "Bad Request", "message": "Field 'status' is required."}), 400

    resource = InfrastructureService.update_status(resource_id, status)
    if not resource:
        return jsonify({"error": "Not Found", "message": "Resource not found."}), 404
    return jsonify(resource.to_dict())


@infrastructure_bp.route("/infrastructure/<int:resource_id>", methods=["DELETE"])
@require_api_key
def delete_infrastructure(resource_id: int):
    if not InfrastructureService.delete_resource(resource_id):
        return jsonify({"error": "Not Found", "message": "Resource not found."}), 404
    return "", 204
