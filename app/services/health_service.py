from app.repositories.health_repository import HealthRepository


class HealthService:
    def __init__(self, repo: HealthRepository | None = None):
        self.repo = repo or HealthRepository()

    def check_ready(self) -> None:
        self.repo.ping()
