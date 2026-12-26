from unittest.mock import Mock

import pytest

from app.exceptions import ForbiddenError
from app.services.user_service import UserService


def test_cannot_update_someone_else():
    repo = Mock()
    with pytest.raises(ForbiddenError):
        UserService(repo).update_user_email(1, 2, "a@example.com", "unused")
    repo.get_by_id.assert_not_called()
