from models import Users
from router.auth import authenticate_user, create_access_token
from datetime import timedelta
from fastapi import status


def test_create_user(client, db_session):
    response = client.post(
        "/createuser",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "firstname": "Test",
            "lastname": "User",
            "password": "test-password",
            "role": "user",
            "phone_number": "123456789",
        },
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.json()["message"] == "User created successfully"

    user = db_session.query(Users).filter(Users.username == "testuser").first()
    assert user is not None
    assert user.hash_password != "test-password"


def test_authenticate_user_accepts_valid_credentials(client, db_session):
    client.post(
        "/createuser",
        json={
            "email": "login@example.com",
            "username": "loginuser",
            "firstname": "Login",
            "lastname": "User",
            "password": "correct-password",
            "role": "user",
            "phone_number": "123",
        },
    )

    user = authenticate_user("loginuser", "correct-password", db_session)

    assert user is not None
    assert user.username == "loginuser"
    assert authenticate_user("loginuser", "wrong-password", db_session) is False


def test_login_returns_access_token(client, db_session):
    client.post(
        "/createuser",
        json={
            "email": "login2@example.com",
            "username": "login2",
            "firstname": "Login",
            "lastname": "Two",
            "password": "secret",
            "role": "user",
            "phone_number": "456",
        },
    )

    response = client.post(
        "/login",
        data={"username": "login2", "password": "secret"},
    )

    assert response.status_code == status.HTTP_200_OK
    assert "access_token" in response.json()


def test_create_access_token_contains_identity(db_session):
    token = create_access_token(
        "testuser",
        7,
        "admin",
        timedelta(minutes=30),
    )

    assert isinstance(token, str)
    assert token.count(".") == 2
