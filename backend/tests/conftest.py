from collections.abc import Callable, Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, Engine, make_url
from sqlalchemy.orm import Session

from app import models  # noqa: F401  (registers every table on Base.metadata)
from app.core.config import settings
from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app as fastapi_app
from app.models.user import User

PASSWORD = "password123"
PASSWORD_HASH = hash_password(PASSWORD)  # hash once: bcrypt is slow on purpose


def _test_database_url() -> URL:
    url = make_url(settings.database_url)
    return url.set(database=f"{url.database}_test")


def _ensure_database(url: URL) -> None:
    admin = create_engine(url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        exists = conn.scalar(
            text("SELECT 1 FROM pg_database WHERE datname = :name"),
            {"name": url.database},
        )
        if not exists:
            conn.execute(text(f'CREATE DATABASE "{url.database}"'))
    admin.dispose()


@pytest.fixture(scope="session")
def engine() -> Generator[Engine, None, None]:
    test_url = _test_database_url()
    _ensure_database(test_url)
    engine = create_engine(test_url)
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def db(engine: Engine) -> Generator[Session, None, None]:
    """One transaction per test, rolled back at the end. commit() inside the
    app only releases a savepoint, so tests never leak data into each other."""
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(
        bind=connection,
        join_transaction_mode="create_savepoint",
        autoflush=False,
        expire_on_commit=False,
    )
    yield session
    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def client(db: Session) -> Generator[TestClient, None, None]:
    def override_get_db() -> Generator[Session, None, None]:
        yield db

    fastapi_app.dependency_overrides[get_db] = override_get_db
    with TestClient(fastapi_app) as test_client:
        yield test_client
    fastapi_app.dependency_overrides.clear()


def _make_user(db: Session, email: str, full_name: str) -> User:
    user = User(email=email, hashed_password=PASSWORD_HASH, full_name=full_name)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def _headers_for(user: User) -> dict[str, str]:
    return {"Authorization": f"Bearer {create_access_token(user.id)}"}


@pytest.fixture
def password() -> str:
    return PASSWORD


@pytest.fixture
def user(db: Session) -> User:
    return _make_user(db, "alice@example.com", "Alice")


@pytest.fixture
def other_user(db: Session) -> User:
    return _make_user(db, "bob@example.com", "Bob")


@pytest.fixture
def auth_headers(user: User) -> dict[str, str]:
    return _headers_for(user)


@pytest.fixture
def other_user_headers(other_user: User) -> dict[str, str]:
    return _headers_for(other_user)


@pytest.fixture
def make_application(
    client: TestClient, auth_headers: dict[str, str]
) -> Callable[..., dict]:
    def _make(headers: dict[str, str] | None = None, **overrides) -> dict:
        payload = {"company": "Acme", "role_title": "Backend Developer", **overrides}
        response = client.post(
            "/api/v1/applications", json=payload, headers=headers or auth_headers
        )
        assert response.status_code == 201, response.text
        return response.json()

    return _make


@pytest.fixture
def sample_application(make_application: Callable[..., dict]) -> dict:
    return make_application(salary_min=40000, salary_max=60000)
