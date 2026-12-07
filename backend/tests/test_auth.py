
from app import models
from app.security import verify_password
from conftest import TestingSessionLocal


def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "sentinel@example.com",
            "password": "Sentinel123!"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == "sentinel@example.com"
    assert data["id"] is not None
    assert data["is_active"] is True
    assert data["created_at"] is not None

    # The password hash must never appear in the API response
    assert "hashed_password" not in data
    assert "password" not in data

    # Verify that the database stores an Argon2 hash
    db = TestingSessionLocal()
    try:
        user = db.query(models.User).filter(
            models.User.email == "sentinel@example.com"
        ).first()

        assert user is not None
        assert user.hashed_password != "Sentinel123!"
        assert verify_password(
            "Sentinel123!",
            user.hashed_password
        )
    finally:
        db.close()


def test_register_duplicate_email(client):
    payload = {
        "email": "sentinel@example.com",
        "password": "Sentinel123!"
    }

    first_response = client.post("/auth/register", json=payload)
    second_response = client.post("/auth/register", json=payload)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_register_invalid_email(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "not-an-email",
            "password": "Sentinel123!"
        }
    )

    assert response.status_code == 422


def test_register_short_password(client):
    response = client.post(
        "/auth/register",
        json={
            "email": "newuser@example.com",
            "password": "abc123"
        }
    )

    assert response.status_code == 422
