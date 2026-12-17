
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from app.security.token import (
    create_access_token,
    verify_access_token,
    SECRET_KEY,
    ALGORITHM,
)


def test_create_admin_token():
    token = create_access_token(
        user_id="1",
        user_type="admin",
    )

    assert isinstance(token, str)


def test_create_employee_token():
    token = create_access_token(
        user_id="EMP001",
        user_type="employee",
    )

    payload = verify_access_token(token)

    assert payload["sub"] == "EMP001"
    assert payload["user_type"] == "employee"


def test_invalid_user_type():
    with pytest.raises(ValueError):
        create_access_token(
            user_id="1",
            user_type="manager",
        )


def test_invalid_token():
    with pytest.raises(jwt.InvalidTokenError):
        verify_access_token("invalid.token.value")


def test_expired_token():
    expired_payload = {
        "sub": "EMP001",
        "user_type": "employee",
        "exp": datetime.now(timezone.utc) - timedelta(minutes=5),
    }

    expired_token = jwt.encode(
        expired_payload,
        SECRET_KEY,
        algorithm=ALGORITHM,
    )

    with pytest.raises(jwt.ExpiredSignatureError):
        verify_access_token(expired_token)
