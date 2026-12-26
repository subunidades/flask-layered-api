import pytest
from pydantic import ValidationError

from app.config import ProductionConfig

GOOD = "k" * 32


@pytest.mark.parametrize("secret", ["short", "change-me-to-32-or-more-random-bytes"])
@pytest.mark.parametrize("field", ["SECRET_KEY", "JWT_SECRET_KEY"])
def test_production_rejects_weak_secrets(field, secret):
    values = {"SECRET_KEY": GOOD, "JWT_SECRET_KEY": GOOD, "SQLALCHEMY_DATABASE_URI": "sqlite://", field: secret}
    with pytest.raises(ValidationError) as error:
        ProductionConfig(**values)
    assert secret not in str(error.value)
