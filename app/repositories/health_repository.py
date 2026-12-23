from sqlalchemy import text

from app.extensions import db


class HealthRepository:
    def ping(self) -> None:
        db.session.execute(text("SELECT 1"))
