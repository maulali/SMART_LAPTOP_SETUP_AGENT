
from types import SimpleNamespace
from unittest.mock import MagicMock

import jwt
import pytest

from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app.security import auth


def test_missing_token():
    with pytest.raises(HTTPException) as exc:
        auth.get_current_user(
            credentials=None,
            db=MagicMock(),
        )

    assert exc.value.status_code == 401


def test_invalid_token(monkeypatch):
    monkeypatch.setattr(
        auth,
        "verify_access_token",
        lambda token: (_ for _ in ()).throw(
            jwt.InvalidTokenError("Invalid token")
        ),
    )

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="invalid-token",
    )

    with pytest.raises(HTTPException) as exc:
        auth.get_current_user(
            credentials=credentials,
            db=MagicMock(),
        )

    assert exc.value.status_code == 401


def test_admin_authentication(monkeypatch):
    monkeypatch.setattr(
        auth,
        "verify_access_token",
        lambda token: {
            "sub": "1",
            "user_type": "admin",
        },
    )

    admin = SimpleNamespace(
        id=1,
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = admin

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="valid-admin-token",
    )

    result = auth.get_current_user(credentials, db)

    assert result["user_type"] == "admin"
    assert result["id"] == 1


def test_employee_authentication(monkeypatch):
    monkeypatch.setattr(
        auth,
        "verify_access_token",
        lambda token: {
            "sub": "10",
            "user_type": "employee",
        },
    )

    employee = SimpleNamespace(
        id=10,
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = employee

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="valid-employee-token",
    )

    result = auth.get_current_user(credentials, db)

    assert result["user_type"] == "employee"
    assert result["id"] == 10



def test_inactive_or_missing_account(monkeypatch):
    monkeypatch.setattr(
        auth,
        "verify_access_token",
        lambda token: {
            "sub": "1",
            "user_type": "admin",
        },
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    credentials = HTTPAuthorizationCredentials(
        scheme="Bearer",
        credentials="valid-token",
    )

    with pytest.raises(HTTPException) as exc:
        auth.get_current_user(
            credentials=credentials,
            db=db,
        )

    assert exc.value.status_code == 401
    assert exc.value.detail == "User account not found or inactive"



def test_employee_cannot_access_admin():
    employee_data = {
        "id": 10,
        "user_type": "employee",
        "user": SimpleNamespace(id=10),
    }

    with pytest.raises(HTTPException) as exc:
        auth.require_admin(employee_data)

    assert exc.value.status_code == 403


def test_admin_cannot_access_employee_only_api():
    admin_data = {
        "id": 1,
        "user_type": "admin",
        "user": SimpleNamespace(id=1),
    }

    with pytest.raises(HTTPException) as exc:
        auth.require_employee(admin_data)

    assert exc.value.status_code == 403
