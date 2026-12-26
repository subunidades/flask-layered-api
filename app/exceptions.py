from flask import Flask, Response, jsonify, request
from pydantic import ValidationError
from werkzeug.exceptions import HTTPException


class AppException(Exception):
    def __init__(self, message: str, status_code: int = 400, error_code: str = "bad_request"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_code = error_code


class ResourceNotFoundError(AppException):
    def __init__(self, message: str = "Requested resource was not found."):
        super().__init__(message, 404, "not_found")


class ForbiddenError(AppException):
    def __init__(self, message: str = "You do not have permission to perform this action."):
        super().__init__(message, 403, "forbidden")


class ConflictError(AppException):
    def __init__(self, message: str = "Resource conflict occurred."):
        super().__init__(message, 409, "conflict")


class UnauthorizedError(AppException):
    def __init__(self, message: str = "Invalid credentials."):
        super().__init__(message, 401, "unauthorized")


class ServiceUnavailableError(AppException):
    def __init__(self, message: str = "Service is temporarily unavailable."):
        super().__init__(message, 503, "service_unavailable")


def problem(status: int, code: str, title: str, detail: str, **extra: object) -> tuple[Response, int]:
    response = jsonify(type=f"https://api.example.com/errors/{code}", title=title, status=status,
                       detail=detail, instance=request.path, **extra)
    response.mimetype = "application/problem+json"
    return response, status


def register_error_handlers(app: Flask) -> None:
    @app.errorhandler(AppException)
    def handle_app(err: AppException):
        return problem(err.status_code, err.error_code, err.error_code.replace("_", " ").title(), err.message)

    @app.errorhandler(ValidationError)
    def handle_validation(err: ValidationError):
        # Messages can quote parts of the input, so only the field and error type are returned.
        errors = [{"loc": e["loc"], "type": e["type"]} for e in err.errors()]
        return problem(422, "validation_error", "Validation Error", "Request payload failed validation.", errors=errors)

    @app.errorhandler(HTTPException)
    def handle_http(err: HTTPException):
        return problem(err.code or 500, "http_error", err.name, err.description or err.name)

    @app.errorhandler(Exception)
    def handle_unexpected(err: Exception):
        app.logger.exception("Unhandled exception occurred")
        return problem(500, "internal_server_error", "Internal Server Error", "An unexpected error occurred.")
