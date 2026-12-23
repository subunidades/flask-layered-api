from flask import Blueprint, Response, jsonify

from app.services.health_service import HealthService

health_bp = Blueprint("health", __name__, url_prefix="/health")
health_service = HealthService()


@health_bp.get("/live")
def live() -> Response:
    return jsonify(status="ok")


@health_bp.get("/ready")
def ready() -> Response:
    health_service.check_ready()
    return jsonify(status="ok")
