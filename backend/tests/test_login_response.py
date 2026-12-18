from uuid import uuid4

from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.db.model_registry import configure_models
from src.modules.users.models.user import User
from src.modules.users.routes import user_routes
from src.modules.users.schemas.user import UserPublic


def test_login_response_excludes_private_user_fields(monkeypatch):
    configure_models()
    user_id = uuid4()
    user = User(
        id=user_id,
        email="example@example.com",
        username="example",
        password_hash="synthetic-hash",
        totp_secret_encrypted="synthetic-secret",
    )

    async def fake_login_service(data):
        return {"user": user, "token": "synthetic-token"}

    monkeypatch.setattr(user_routes, "login_service", fake_login_service)
    app = FastAPI()
    app.include_router(user_routes.router)

    with TestClient(app) as client:
        response = client.post(
            "/login", json={"email": "example@example.com", "password": "example"}
        )

    assert response.status_code == 200
    assert response.json() == {
        "user": {
            "id": str(user_id),
            "email": "example@example.com",
            "username": "example",
        },
        "token": "synthetic-token",
    }
    assert UserPublic.model_validate(user).id == user_id
