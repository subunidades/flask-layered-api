# Flask API

Layered Flask API (routes → services → repositories) with JWT roles, Postgres, Redis and Celery.

## Quick start (Docker)

```bash
cp .env.example .env   # then replace every value; production rejects the example secrets
docker compose up --build
```

The API is served over HTTPS by Caddy. Set `DOMAIN` in `.env` to a domain that points at your server; with `localhost` the certificate is self-signed. Register and login allow 5 requests per minute per IP. Migrations run once, in the `migrate` service, before the API and workers start.

Compose runs two API replicas and two workers. The API is reachable only through Caddy (port 8000 is no longer published). This is redundancy on one server: the server, Postgres, Redis and Caddy are still single points of failure.

The `backup` service dumps the database daily to the `backups` volume and keeps about a week. That volume is on the same server, so copy the dumps elsewhere:

```bash
docker compose cp backup:/backups ./db-backups
```

## Local development

Needs Python 3.12 and a reachable Postgres and Redis (Compose does not publish their ports).

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Add to `.env`:

```
SQLALCHEMY_DATABASE_URI=postgresql+psycopg://postgres:<POSTGRES_PASSWORD>@localhost:5432/app_db
RATELIMIT_STORAGE_URI=redis://localhost:6379/2
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1
```

Then:

```bash
flask db upgrade
flask run
celery -A app.tasks.celery_app.celery worker --loglevel=info   # separate terminal
```

## Tests

```bash
pip install -r requirements-dev.txt
ruff check . && mypy app && python -m pytest
```

Tests use in-memory SQLite and ignore `.env`.

## API

- `POST /api/v1/auth/register`: `{"email", "password"}`, password 12+ characters
- `POST /api/v1/auth/login`: returns an access token, valid 15 minutes
- `GET /health/live`, `GET /health/ready`

`PATCH /api/v1/users/<id>/email`

- Header: `Authorization: Bearer <JWT>`, with the user ID as identity and a `role` claim of `member` or `admin`
- Body: `{"email": "new@example.com", "current_password": "..."}`
- A wrong password returns 403. Limited to 5 requests per minute per user
- Users can only change their own email, admins included
- Errors are `application/problem+json`: 401, 403, 404, 409, 422, 429. Validation errors list only the field and error type

## Known limitation

Register, and email change after the password check, return 409 for an address already in use, so someone can learn that an account exists. Rate limits slow this down. Hiding it needs email confirmation, which is not built.

## Migrations

```bash
flask db migrate -m "describe change"
flask db upgrade
```

Review generated files before committing them.

## Layout

- `app/api/v1/`: HTTP controllers and schemas
- `app/services/`: business rules and commits (no Flask imports)
- `app/repositories/`: database queries
- `app/models/`: ORM models
- `app/tasks/`: Celery app and tasks

## Not included yet

Refresh tokens, token revocation, email verification, and any caller for the sample Celery task.
