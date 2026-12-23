from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash, generate_password_hash

from app.exceptions import ConflictError, UnauthorizedError
from app.extensions import db
from app.models.user import User
from app.repositories.user_repository import UserRepository

# Checked when no user matches, so response time does not reveal which emails exist.
_DUMMY_HASH = generate_password_hash("not-a-real-password")


class AuthService:
    def __init__(self, user_repo: UserRepository | None = None):
        self.user_repo = user_repo or UserRepository()

    def register(self, email: str, password: str) -> User:
        if self.user_repo.get_by_email(email):
            raise ConflictError("Email address is already in use.")
        user = self.user_repo.add(User(email=email, password_hash=generate_password_hash(password)))
        try:
            db.session.commit()
        except IntegrityError as exc:
            db.session.rollback()
            raise ConflictError("Email address is already in use.") from exc
        return user

    def authenticate(self, email: str, password: str) -> User:
        user = self.user_repo.get_by_email(email)
        valid = check_password_hash(user.password_hash if user else _DUMMY_HASH, password)
        if not user or not valid or not user.is_active:
            raise UnauthorizedError()
        return user
