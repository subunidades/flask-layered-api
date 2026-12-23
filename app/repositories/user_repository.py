from sqlalchemy import select

from app.extensions import db
from app.models.user import User


class UserRepository:
    def get_by_id(self, user_id: int) -> User | None:
        return db.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return db.session.execute(select(User).where(User.email == email)).scalar_one_or_none()

    def add(self, user: User) -> User:
        db.session.add(user)
        return user
