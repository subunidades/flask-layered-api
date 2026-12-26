from flask import Blueprint, Response, jsonify, request
from flask_jwt_extended import create_access_token, get_jwt_identity

from app.api.v1.schemas import LoginSchema, RegisterSchema, UpdateEmailSchema, UserResponseSchema
from app.extensions import limiter
from app.security import require_roles
from app.services.auth_service import AuthService
from app.services.user_service import UserService

users_bp = Blueprint("users", __name__, url_prefix="/users")
user_service = UserService()
auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
auth_service = AuthService()


@auth_bp.post("/register")
@limiter.limit("5 per minute")
def register() -> tuple[Response, int]:
    data = RegisterSchema.model_validate(request.get_json())
    user = auth_service.register(data.email, data.password.get_secret_value())
    return jsonify(UserResponseSchema.model_validate(user).model_dump()), 201


@auth_bp.post("/login")
@limiter.limit("5 per minute")
def login() -> tuple[Response, int]:
    data = LoginSchema.model_validate(request.get_json())
    user = auth_service.authenticate(data.email, data.password.get_secret_value())
    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify(access_token=token, token_type="Bearer"), 200


@users_bp.patch("/<int:user_id>/email")
@require_roles("admin", "member")
@limiter.limit("5 per minute", key_func=lambda: get_jwt_identity())  # limits password guessing
def update_email(user_id: int) -> tuple[Response, int]:
    payload = UpdateEmailSchema.model_validate(request.get_json())
    user = user_service.update_user_email(
        int(get_jwt_identity()), user_id, payload.email, payload.current_password.get_secret_value()
    )
    return jsonify(UserResponseSchema.model_validate(user).model_dump()), 200
