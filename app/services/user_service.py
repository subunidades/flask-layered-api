from sqlalchemy.exc import IntegrityError
from werkzeug.security import check_password_hash

from app.exceptions import ConflictError, ForbiddenError, ResourceNotFoundError
from app.extensions import db
from app.models.user import User
from app.repositories.user_repository import UserRepository


class UserService:
    def __init__(self, user_repo: UserRepository | None = None):
        self.user_repo = user_repo or UserRepository()

    def update_user_email(
        self, actor_id: int, target_user_id: int, new_email: str, current_password: str
    ) -> User:
        if actor_id != target_user_id:
            raise ForbiddenError("Users may only update their own email address.")
        user = self.user_repo.get_by_id(target_user_id)
        if not user or not user.is_active:
            raise ResourceNotFoundError(f"User {target_user_id} not found.")
        # Checked before the email lookup, so a stolen token alone cannot probe for accounts.
        if not check_password_hash(user.password_hash, current_password):
            raise ForbiddenError("Current password is incorrect.")
        existing = self.user_repo.get_by_email(new_email)
        if existing and existing.id != target_user_id:
            raise ConflictError("Email address is already in use.")
        user.email = new_email
        try:
            db.session.commit()
        except IntegrityError as exc:
            db.session.rollback()
            raise ConflictError("Email address is already in use.") from exc
        return user
