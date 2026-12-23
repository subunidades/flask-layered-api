import pytest
from flask_jwt_extended import create_access_token
from sqlalchemy import event
from sqlalchemy.orm import scoped_session, sessionmaker

from app import create_app
from app.config import TestingConfig
from app.extensions import db as _db
from app.extensions import limiter


@pytest.fixture(scope="session")
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        # SQLite needs explicit BEGIN for savepoints to roll back correctly.
        event.listen(_db.engine, "connect", lambda c, _: setattr(c, "isolation_level", None))
        event.listen(_db.engine, "begin", lambda c: c.exec_driver_sql("BEGIN"))
        _db.create_all()
        yield app
        _db.drop_all()


@pytest.fixture
def db_session(app):
    connection = _db.engine.connect()
    transaction = connection.begin()
    original = _db.session
    _db.session = scoped_session(sessionmaker(bind=connection, join_transaction_mode="create_savepoint"))
    yield _db.session
    _db.session.remove()
    _db.session = original
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(app, db_session):
    limiter.reset()
    return app.test_client()


@pytest.fixture
def auth_headers(app):
    def make(user_id: int = 1, role: str = "member") -> dict[str, str]:
        token = create_access_token(identity=str(user_id), additional_claims={"role": role})
        return {"Authorization": f"Bearer {token}"}
    return make
