import uuid

from flask import Flask, Response, g, request
from werkzeug.middleware.proxy_fix import ProxyFix

from app.api.health import health_bp
from app.config import BaseConfig, ProductionConfig
from app.exceptions import register_error_handlers
from app.extensions import db, jwt, limiter, migrate
from app.logging_config import configure_logging
from app.security import register_jwt_errors

REQUEST_ID_HEADER = "X-Request-ID"


def create_app(config_class: type[BaseConfig] = ProductionConfig) -> Flask:
    config_instance = config_class()  # type: ignore[call-arg]  # values come from the environment
    configure_logging(config_instance.LOG_LEVEL)

    app = Flask(__name__)
    app.config.from_mapping(config_instance.model_dump())

    if config_instance.TRUSTED_PROXIES:
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=config_instance.TRUSTED_PROXIES)  # type: ignore[method-assign]

    _init_extensions(app)
    _register_request_id_middleware(app)
    _register_blueprints(app)
    app.register_blueprint(health_bp)
    register_error_handlers(app)

    return app


def _init_extensions(app: Flask) -> None:
    db.init_app(app)
    jwt.init_app(app)
    limiter.init_app(app)
    register_jwt_errors(jwt)

    # Imported so that Alembic autogenerate can see every model.
    from app import models  # noqa: F401

    migrate.init_app(app, db)


def _register_request_id_middleware(app: Flask) -> None:
    @app.before_request
    def assign_request_id() -> None:
        # Accept a client-supplied ID only if it is a valid UUID.
        try:
            g.request_id = str(uuid.UUID(request.headers.get(REQUEST_ID_HEADER, "")))
        except ValueError:
            g.request_id = str(uuid.uuid4())

    @app.after_request
    def add_request_id_header(response: Response) -> Response:
        if "request_id" in g:
            response.headers[REQUEST_ID_HEADER] = g.request_id
        return response


def _register_blueprints(app: Flask) -> None:
    from app.api.v1 import api_v1_bp

    app.register_blueprint(api_v1_bp, url_prefix="/api/v1")
