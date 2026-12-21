from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.models.admin import Admin
from app.schemas.admin import AdminCreateResponse
from app.security.password import verify_password
from app.services.admin_service import create_admin


def test_create_admin_success():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None
    db.refresh.side_effect = lambda admin: setattr(admin, "id", 3)

    admin = create_admin(
        db=db,
        name="New Admin",
        email="NEWADMIN@COMPANY.COM",
        password="StrongPassword123",
    )

    assert admin.id == 3
    assert admin.name == "New Admin"
    assert admin.email == "newadmin@company.com"
    assert admin.is_active is True
    db.commit.assert_called_once()


def test_duplicate_admin_email():
    existing_admin = Admin(
        name="Existing Admin",
        email="admin@company.com",
        password_hash="existing-hash",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = existing_admin

    with pytest.raises(HTTPException) as exc:
        create_admin(
            db=db,
            name="Another Admin",
            email="admin@company.com",
            password="StrongPassword123",
        )

    assert exc.value.status_code == 409
    assert exc.value.detail == "Admin with this email already exists"
    db.commit.assert_not_called()


def test_admin_password_is_hashed():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    admin = create_admin(
        db=db,
        name="Hash Test",
        email="hash@example.com",
        password="StrongPassword123",
    )

    assert admin.password_hash != "StrongPassword123"
    assert verify_password(
        "StrongPassword123",
        admin.password_hash,
    )


def test_admin_response_excludes_password():
    response = AdminCreateResponse(
        id=3,
        name="New Admin",
        email="newadmin@company.com",
        is_active=True,
    )

    response_data = response.model_dump()

    assert "password" not in response_data
    assert "password_hash" not in response_data
    assert response_data["email"] == "newadmin@company.com"
