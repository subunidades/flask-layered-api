# Architecture rules

Follow these when writing or reviewing code here.

## Layers
- `app/api/`: parse, validate with Pydantic v2, call one service method, serialize. No queries or business rules.
- `app/services/`: business rules and transaction boundaries (commit and rollback). Never import `flask` or `flask_jwt_extended`; pass `actor_id` in. Needs an app context for `db.session`.
- `app/repositories/`: SQLAlchemy 2.0 queries, `add` and `delete`. Never commit.

## Conventions
- Errors: raise `AppException` subclasses; responses are `application/problem+json`, with no submitted input echoed.
- `create_app` defaults to `ProductionConfig`. `TestingConfig` never reads the environment or `.env`.
- Celery tasks use `@shared_task` and are listed in `include` in `celery_app.py`.
- Emails are stored lowercase. Never log passwords or tokens.
- Production dependencies are pinned in `requirements.txt`, dev tools in `requirements-dev.txt`.
- Before finishing: `ruff check . && mypy app && python -m pytest`.
