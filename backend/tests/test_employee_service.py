
import hashlib
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.services import employee_service


def create_mock_db(employee=None):
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = employee
    return db


def test_activate_employee_success(monkeypatch):
    token = "valid-activation-token"

    employee = SimpleNamespace(
        id=10,
        emp_id="EMP010",
        email="employee@example.com",
        is_active=False,
        activation_token_hash=hashlib.sha256(
            token.encode()
        ).hexdigest(),
        activation_expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        password_hash="old-hash",
    )

    db = create_mock_db(employee)

    monkeypatch.setattr(
        employee_service,
        "hash_password",
        lambda password: "new-password-hash",
    )

    result = employee_service.activate_employee(
        db=db,
        activation_token=token,
        password="SecurePass123",
    )

    assert employee.is_active is True
    assert employee.password_hash == "new-password-hash"
    assert employee.activation_token_hash is None
    assert employee.activation_expires_at is None
    assert result["is_active"] is True

    db.commit.assert_called_once()


def test_activate_employee_invalid_token():
    db = create_mock_db()

    with pytest.raises(HTTPException) as exc:
        employee_service.activate_employee(
            db=db,
            activation_token="invalid-token",
            password="SecurePass123",
        )

    assert exc.value.status_code == 400
    db.commit.assert_not_called()


def test_activate_employee_expired_token():
    token = "expired-token"

    employee = SimpleNamespace(
        id=11,
        emp_id="EMP011",
        email="expired@example.com",
        is_active=False,
        activation_token_hash=hashlib.sha256(
            token.encode()
        ).hexdigest(),
        activation_expires_at=datetime.now(timezone.utc) - timedelta(hours=1),
        password_hash="old-hash",
    )

    db = create_mock_db(employee)

    with pytest.raises(HTTPException) as exc:
        employee_service.activate_employee(
            db=db,
            activation_token=token,
            password="SecurePass123",
        )

    assert exc.value.status_code == 400
    db.commit.assert_not_called()


def test_activate_employee_token_is_one_time():
    token = "used-token"

    employee = SimpleNamespace(
        id=12,
        emp_id="EMP012",
        email="used@example.com",
        is_active=False,
        activation_token_hash=hashlib.sha256(
            token.encode()
        ).hexdigest(),
        activation_expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        password_hash="old-hash",
    )

    db = create_mock_db(employee)

    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(
        employee_service,
        "hash_password",
        lambda password: "new-password-hash",
    )

    employee_service.activate_employee(
        db=db,
        activation_token=token,
        password="SecurePass123",
    )

    assert employee.activation_token_hash is None
    assert employee.activation_expires_at is None

    monkeypatch.undo()


def test_activate_already_active_employee():
    token = "already-active-token"

    employee = SimpleNamespace(
        id=13,
        emp_id="EMP013",
        email="active@example.com",
        is_active=True,
        activation_token_hash=hashlib.sha256(
            token.encode()
        ).hexdigest(),
        activation_expires_at=datetime.now(timezone.utc) + timedelta(hours=1),
        password_hash="existing-hash",
    )

    db = create_mock_db(employee)

    with pytest.raises(HTTPException) as exc:
        employee_service.activate_employee(
            db=db,
            activation_token=token,
            password="SecurePass123",
        )

    assert exc.value.status_code == 400
    db.commit.assert_not_called()
