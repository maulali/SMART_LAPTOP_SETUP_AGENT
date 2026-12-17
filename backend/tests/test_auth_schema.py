import pytest
from pydantic import ValidationError

from app.schemas.auth import LoginRequest, LoginResponse


def test_valid_admin_login_request():
    request = LoginRequest(
        email="admin@example.com",
        password="SecurePass123",
        user_type="admin",
    )

    assert request.user_type == "admin"


def test_valid_employee_login_request():
    request = LoginRequest(
        email="employee@example.com",
        password="SecurePass123",
        user_type="employee",
    )

    assert request.user_type == "employee"


def test_invalid_email():
    with pytest.raises(ValidationError):
        LoginRequest(
            email="invalid-email",
            password="SecurePass123",
            user_type="admin",
        )


def test_empty_password():
    with pytest.raises(ValidationError):
        LoginRequest(
            email="admin@example.com",
            password="",
            user_type="admin",
        )


def test_login_response():
    response = LoginResponse(
        access_token="sample-jwt-token",
        user_id=1,
        user_type="admin",
    )

    assert response.token_type == "bearer"
    assert response.user_id == 1