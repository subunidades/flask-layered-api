import logging

from sqlalchemy.exc import SQLAlchemyError

from app.exceptions import ServiceUnavailableError
from app.repositories.health_repository import HealthRepository

logger = logging.getLogger(__name__)


class HealthService:
    def __init__(self, repo: HealthRepository | None = None):
        self.repo = repo or HealthRepository()

    def check_ready(self) -> None:
        try:
            self.repo.ping()
        except SQLAlchemyError as exc:
            logger.exception("Database readiness check failed")
            raise ServiceUnavailableError("Database is unreachable.") from exc
