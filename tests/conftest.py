import os

# До импорта приложения: load_dotenv не перезаписывает уже заданные переменные
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET"] = "test-jwt-secret-" + "x" * 32
os.environ["ADMIN_API_KEY"] = "test-admin-key-" + "x" * 32
os.environ["ANTHROPIC_API_KEY"] = "test"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    session = sessionmaker(bind=engine)

    def override():
        db = session()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


@pytest.fixture
def admin():
    return {"X-Admin-Key": os.environ["ADMIN_API_KEY"]}


@pytest.fixture
def user(client):
    creds = {"email": "a@example.com", "password": "password"}
    assert client.post("/auth/register", json=creds).status_code == 200
    token = client.post("/auth/login", json=creds).json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
