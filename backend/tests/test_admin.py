from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.models.admin import Admin
from app.schemas.admin import AdminCreateResponse
from app.security.password import verify_password
from app.services.admin_service import create_admin
from app.schemas.admin import AdminListResponse
from app.services.admin_service import get_all_admins
from app.services.admin_service import get_admin_by_id
from app.services.admin_service import update_admin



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




def test_get_all_admins_success():
    admin1 = Admin(
        id=1,
        name="Admin One",
        email="admin1@example.com",
        password_hash="hash1",
        is_active=True,
    )

    admin2 = Admin(
        id=2,
        name="Admin Two",
        email="admin2@example.com",
        password_hash="hash2",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.order_by.return_value.all.return_value = [
        admin1,
        admin2,
    ]

    result = get_all_admins(db)

    assert result["total"] == 2
    assert len(result["admins"]) == 2
    assert result["admins"][0].email == "admin1@example.com"
    assert result["admins"][1].email == "admin2@example.com"


def test_get_all_admins_empty():
    db = MagicMock()
    db.query.return_value.order_by.return_value.all.return_value = []

    result = get_all_admins(db)

    assert result["total"] == 0
    assert result["admins"] == []



def test_get_admin_by_id_success():
    admin = Admin(
        id=2,
        name="Test Admin",
        email="test@example.com",
        password_hash="hashed-password",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = admin

    result = get_admin_by_id(db=db, admin_id=2)

    assert result.id == 2
    assert result.name == "Test Admin"
    assert result.email == "test@example.com"


def test_get_admin_by_id_not_found():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc:
        get_admin_by_id(db=db, admin_id=999)

    assert exc.value.status_code == 404
    assert exc.value.detail == "Admin not found"



def test_update_admin_success():
    admin = Admin(
        id=2,
        name="Old Name",
        email="old@example.com",
        password_hash="hashed-password",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = admin

    result = update_admin(
        db=db,
        admin_id=2,
        update_data={"name": "New Name", "is_active": False},
    )

    assert result.name == "New Name"
    assert result.is_active is False
    db.commit.assert_called_once()
    db.refresh.assert_called_once_with(admin)

def test_update_admin_email_normalized():
    admin = Admin(
        id=2,
        name="Test Admin",
        email="old@example.com",
        password_hash="hashed-password",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [
        admin,
        None,
    ]

    result = update_admin(
        db=db,
        admin_id=2,
        update_data={"email": " NEW@EXAMPLE.COM "},
    )

    assert result.email == "new@example.com"
    db.commit.assert_called_once()

def test_update_admin_not_found():
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(HTTPException) as exc:
        update_admin(db, 999, {"name": "New Name"})

    assert exc.value.status_code == 404
    assert exc.value.detail == "Admin not found"

def test_update_admin_no_fields():
    admin = Admin(
        id=2,
        name="Test Admin",
        email="test@example.com",
        password_hash="hashed-password",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = admin

    with pytest.raises(HTTPException) as exc:
        update_admin(db, 2, {})

    assert exc.value.status_code == 400
    assert exc.value.detail == "No fields provided for update"

def test_update_admin_duplicate_email():
    admin = Admin(
        id=2,
        name="Test Admin",
        email="old@example.com",
        password_hash="hashed-password",
        is_active=True,
    )

    existing_admin = Admin(
        id=3,
        name="Existing Admin",
        email="taken@example.com",
        password_hash="hashed-password",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.side_effect = [
        admin,
        existing_admin,
    ]

    with pytest.raises(HTTPException) as exc:
        update_admin(db, 2, {"email": "taken@example.com"})

    assert exc.value.status_code == 409
    assert exc.value.detail == "Admin with this email already exists"

def test_update_admin_null_value():
    admin = Admin(
        id=2,
        name="Test Admin",
        email="test@example.com",
        password_hash="hashed-password",
        is_active=True,
    )

    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = admin

    with pytest.raises(HTTPException) as exc:
        update_admin(db, 2, {"name": None})

    assert exc.value.status_code == 422
    assert exc.value.detail == "Update fields cannot be null"




