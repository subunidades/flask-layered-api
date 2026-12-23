from collections.abc import Callable
from functools import wraps

from flask_jwt_extended import JWTManager, get_jwt, verify_jwt_in_request

from app.exceptions import ForbiddenError, problem


def require_roles(*allowed_roles: str) -> Callable:
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(*args: object, **kwargs: object) -> object:
            verify_jwt_in_request()
            if get_jwt().get("role") not in allowed_roles:
                raise ForbiddenError("Insufficient permissions for this resource.")
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def register_jwt_errors(jwt: JWTManager) -> None:
    def unauthorized(detail: str):
        return problem(401, "unauthorized", "Unauthorized", detail)

    jwt.unauthorized_loader(unauthorized)
    jwt.invalid_token_loader(unauthorized)
    jwt.expired_token_loader(lambda _header, _payload: unauthorized("Token has expired."))
