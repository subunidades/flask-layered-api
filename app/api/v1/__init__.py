from flask import Blueprint

from app.api.v1.routes import auth_bp, users_bp

api_v1_bp = Blueprint("api_v1", __name__)
api_v1_bp.register_blueprint(auth_bp)
api_v1_bp.register_blueprint(users_bp)
