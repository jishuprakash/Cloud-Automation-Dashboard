"""Deployment API routes."""
from flask import Blueprint, jsonify, request

from app.services.deployment_service import DeploymentService
from app.utils.auth import require_api_key

deployments_bp = Blueprint("deployments", __name__)


@deployments_bp.route("/deployments", methods=["GET"])
def list_deployments():
    environment = request.args.get("environment")
    limit = min(int(request.args.get("limit", 50)), 100)
    deployments = DeploymentService.list_deployments(environment, limit)
    return jsonify({"data": [d.to_dict() for d in deployments], "count": len(deployments)})


@deployments_bp.route("/deployments/<int:deployment_id>", methods=["GET"])
def get_deployment(deployment_id: int):
    deployment = DeploymentService.get_deployment(deployment_id)
    if not deployment:
        return jsonify({"error": "Not Found", "message": "Deployment not found."}), 404
    return jsonify(deployment.to_dict())


@deployments_bp.route("/deployments", methods=["POST"])
@require_api_key
def create_deployment():
    payload = request.get_json(silent=True) or {}
    name = payload.get("name")
    if not name:
        return jsonify({"error": "Bad Request", "message": "Field 'name' is required."}), 400

    deployment = DeploymentService.create_deployment(
        name=name,
        environment=payload.get("environment", "staging"),
        version=payload.get("version"),
        triggered_by=payload.get("triggered_by"),
    )
    return jsonify(deployment.to_dict()), 201


@deployments_bp.route("/deployments/<int:deployment_id>", methods=["PATCH"])
@require_api_key
def update_deployment(deployment_id: int):
    payload = request.get_json(silent=True) or {}
    status = payload.get("status")
    if not status:
        return jsonify({"error": "Bad Request", "message": "Field 'status' is required."}), 400

    deployment = DeploymentService.update_status(
        deployment_id, status, payload.get("logs")
    )
    if not deployment:
        return jsonify({"error": "Not Found", "message": "Deployment not found."}), 404
    return jsonify(deployment.to_dict())


@deployments_bp.route("/deployments/<int:deployment_id>", methods=["DELETE"])
@require_api_key
def delete_deployment(deployment_id: int):
    if not DeploymentService.delete_deployment(deployment_id):
        return jsonify({"error": "Not Found", "message": "Deployment not found."}), 404
    return "", 204
