
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.services import auth_service


def test_admin_login_success(monkeypatch):
    admin = SimpleNamespace(
        id=1,
        email="admin@example.com",
        password_hash="hashed-password",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = admin

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed: True,
    )

    monkeypatch.setattr(
        auth_service,
        "create_access_token",
        lambda user_id, user_type: "admin-jwt-token",
    )

    result = auth_service.authenticate_user(
        db=db,
        email="admin@example.com",
        password="SecurePass123",
        user_type="admin",
    )

    assert result["access_token"] == "admin-jwt-token"
    assert result["user_type"] == "admin"
    assert result["user_id"] == 1


def test_employee_login_success(monkeypatch):
    employee = SimpleNamespace(
        id=10,
        email="employee@example.com",
        password_hash="hashed-password",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = employee

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed: True,
    )

    monkeypatch.setattr(
        auth_service,
        "create_access_token",
        lambda user_id, user_type: "employee-jwt-token",
    )

    result = auth_service.authenticate_user(
        db=db,
        email="employee@example.com",
        password="SecurePass123",
        user_type="employee",
    )

    assert result["access_token"] == "employee-jwt-token"
    assert result["user_type"] == "employee"
    assert result["user_id"] == 10


def test_invalid_password(monkeypatch):
    admin = SimpleNamespace(
        id=1,
        email="admin@example.com",
        password_hash="hashed-password",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = admin

    monkeypatch.setattr(
        auth_service,
        "verify_password",
        lambda password, hashed: False,
    )

    with pytest.raises(HTTPException) as exc:
        auth_service.authenticate_user(
            db,
            "admin@example.com",
            "WrongPassword",
            "admin",
        )

    assert exc.value.status_code == 401


def test_user_not_found():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc:
        auth_service.authenticate_user(
            db,
            "unknown@example.com",
            "SecurePass123",
            "admin",
        )

    assert exc.value.status_code == 401


def test_inactive_account():
    admin = SimpleNamespace(
        id=1,
        email="admin@example.com",
        password_hash="hashed-password",
        is_active=False,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = admin

    with pytest.raises(HTTPException) as exc:
        auth_service.authenticate_user(
            db,
            "admin@example.com",
            "SecurePass123",
            "admin",
        )

    assert exc.value.status_code == 401


def test_invalid_user_type():
    db = MagicMock()

    with pytest.raises(HTTPException) as exc:
        auth_service.authenticate_user(
            db,
            "user@example.com",
            "SecurePass123",
            "manager",
        )

    assert exc.value.status_code == 400
