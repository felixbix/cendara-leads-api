import os

# Set a harmless default before importing the application. The tests use their
# own isolated in-memory SQLite engine and never need the real Neon database.
os.environ.setdefault("DATABASE_URL", "sqlite:///./test-cendara.db")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

import main
from main import get_session


@pytest.fixture()
def client(monkeypatch):
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(test_engine)

    def get_test_session():
        with Session(test_engine) as session:
            yield session

    # The application lifespan creates tables on the selected engine.
    monkeypatch.setattr(main, "engine", test_engine)
    main.app.dependency_overrides[get_session] = get_test_session

    try:
        with TestClient(main.app) as test_client:
            yield test_client
    finally:
        main.app.dependency_overrides.clear()
        test_engine.dispose()
