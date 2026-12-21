from unittest.mock import MagicMock

from fastapi.testclient import TestClient

from app.main import app
from app.database.session import get_db
from app.security.auth import get_current_user


client = TestClient(app)


def test_create_admin_without_token():
    response = client.post(
        "/api/admin/create",
        json={
            "name": "Test Admin",
            "email": "test@example.com",
            "password": "StrongPassword123",
        },
    )

    assert response.status_code == 401


def test_create_admin_with_employee_token():
    employee_user = {
        "id": 10,
        "user_type": "employee",
        "user": MagicMock(),
    }

    app.dependency_overrides[get_current_user] = lambda: employee_user

    try:
        response = client.post(
            "/api/admin/create",
            json={
                "name": "Test Admin",
                "email": "test@example.com",
                "password": "StrongPassword123",
            },
        )

        assert response.status_code == 403

    finally:
        app.dependency_overrides.clear()


def test_create_admin_with_admin_access():
    admin_user = {
        "id": 1,
        "user_type": "admin",
        "user": MagicMock(),
    }

    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_current_user] = lambda: admin_user
    app.dependency_overrides[get_db] = override_get_db

    mock_db.query.return_value.filter.return_value.first.return_value = None

    def refresh_admin(admin):
        admin.id = 3

    mock_db.refresh.side_effect = refresh_admin

    try:
        response = client.post(
            "/api/admin/create",
            json={
                "name": "API Test Admin",
                "email": "api-test@example.com",
                "password": "StrongPassword123",
            },
        )

        assert response.status_code == 201

        data = response.json()

        assert data["id"] == 3
        assert data["name"] == "API Test Admin"
        assert data["email"] == "api-test@example.com"
        assert data["is_active"] is True

        assert "password" not in data
        assert "password_hash" not in data

    finally:
        app.dependency_overrides.clear()



def test_list_admins_without_token():
    response = client.get("/api/admin/")

    assert response.status_code == 401


def test_list_admins_with_employee_access():
    employee_user = {
        "id": 10,
        "user_type": "employee",
        "user": MagicMock(),
    }

    app.dependency_overrides[get_current_user] = lambda: employee_user

    try:
        response = client.get("/api/admin/")

        assert response.status_code == 403

    finally:
        app.dependency_overrides.clear()


def test_list_admins_with_admin_access():
    from app.models.admin import Admin

    admin_user = {
        "id": 1,
        "user_type": "admin",
        "user": MagicMock(),
    }

    admin1 = Admin(
        id=1,
        name="Admin One",
        email="admin1@example.com",
        password_hash="secret-hash-1",
        is_active=True,
    )

    admin2 = Admin(
        id=2,
        name="Admin Two",
        email="admin2@example.com",
        password_hash="secret-hash-2",
        is_active=True,
    )

    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    mock_db.query.return_value.order_by.return_value.all.return_value = [
        admin1,
        admin2,
    ]

    app.dependency_overrides[get_current_user] = lambda: admin_user
    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.get("/api/admin/")

        assert response.status_code == 200

        data = response.json()

        assert data["total"] == 2
        assert len(data["admins"]) == 2
        assert data["admins"][0]["email"] == "admin1@example.com"
        assert data["admins"][1]["email"] == "admin2@example.com"

        assert "password_hash" not in response.text
        assert "secret-hash-1" not in response.text
        assert "secret-hash-2" not in response.text

    finally:
        app.dependency_overrides.clear()

def test_get_admin_without_token():
    response = client.get("/api/admin/2")
    assert response.status_code == 401


def test_get_admin_with_employee_access():
    employee_user = {
        "id": 10,
        "user_type": "employee",
        "user": MagicMock(),
    }

    app.dependency_overrides[get_current_user] = lambda: employee_user

    try:
        response = client.get("/api/admin/2")
        assert response.status_code == 403
    finally:
        app.dependency_overrides.clear()


def test_get_admin_with_admin_access():
    from app.models.admin import Admin

    admin_user = {
        "id": 1,
        "user_type": "admin",
        "user": MagicMock(),
    }

    admin = Admin(
        id=2,
        name="Test Admin",
        email="test@example.com",
        password_hash="secret-hash",
        is_active=True,
    )

    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    mock_db.query.return_value.filter.return_value.first.return_value = admin

    app.dependency_overrides[get_current_user] = lambda: admin_user
    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.get("/api/admin/2")

        assert response.status_code == 200
        assert response.json()["id"] == 2
        assert response.json()["email"] == "test@example.com"
        assert "password_hash" not in response.json()
    finally:
        app.dependency_overrides.clear()


def test_get_admin_not_found():
    admin_user = {
        "id": 1,
        "user_type": "admin",
        "user": MagicMock(),
    }

    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    mock_db.query.return_value.filter.return_value.first.return_value = None

    app.dependency_overrides[get_current_user] = lambda: admin_user
    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.get("/api/admin/999")

        assert response.status_code == 404
        assert response.json()["detail"] == "Admin not found"
    finally:
        app.dependency_overrides.clear()





def test_update_admin_without_token():
    response = client.put(
        "/api/admin/2",
        json={"name": "Updated Admin"},
    )

    assert response.status_code == 401


def test_update_admin_with_employee_access():
    employee_user = {
        "id": 10,
        "user_type": "employee",
        "user": MagicMock(),
    }

    app.dependency_overrides[get_current_user] = lambda: employee_user

    try:
        response = client.put(
            "/api/admin/2",
            json={"name": "Updated Admin"},
        )

        assert response.status_code == 403

    finally:
        app.dependency_overrides.clear()


def test_update_admin_with_admin_access():
    from app.models.admin import Admin

    admin_user = {
        "id": 1,
        "user_type": "admin",
        "user": MagicMock(),
    }

    admin = Admin(
        id=2,
        name="Old Name",
        email="old@example.com",
        password_hash="secret-hash",
        is_active=True,
    )

    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    mock_db.query.return_value.filter.return_value.first.return_value = admin

    app.dependency_overrides[get_current_user] = lambda: admin_user
    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.put(
            "/api/admin/2",
            json={"name": "Updated Name", "is_active": False},
        )

        assert response.status_code == 200
        assert response.json()["name"] == "Updated Name"
        assert response.json()["is_active"] is False
        assert "password_hash" not in response.json()

        mock_db.commit.assert_called_once()

    finally:
        app.dependency_overrides.clear()


def test_update_admin_not_found():
    admin_user = {
        "id": 1,
        "user_type": "admin",
        "user": MagicMock(),
    }

    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    mock_db.query.return_value.filter.return_value.first.return_value = None

    app.dependency_overrides[get_current_user] = lambda: admin_user
    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.put(
            "/api/admin/999",
            json={"name": "Updated Name"},
        )

        assert response.status_code == 404
        assert response.json()["detail"] == "Admin not found"

    finally:
        app.dependency_overrides.clear()


def test_update_admin_duplicate_email():
    from app.models.admin import Admin

    admin_user = {
        "id": 1,
        "user_type": "admin",
        "user": MagicMock(),
    }

    admin = Admin(
        id=2,
        name="Test Admin",
        email="old@example.com",
        password_hash="secret-hash",
        is_active=True,
    )

    existing_admin = Admin(
        id=3,
        name="Existing Admin",
        email="taken@example.com",
        password_hash="secret-hash",
        is_active=True,
    )

    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    mock_db.query.return_value.filter.return_value.first.side_effect = [
        admin,
        existing_admin,
    ]

    app.dependency_overrides[get_current_user] = lambda: admin_user
    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.put(
            "/api/admin/2",
            json={"email": "taken@example.com"},
        )

        assert response.status_code == 409
        assert response.json()["detail"] == (
            "Admin with this email already exists"
        )

    finally:
        app.dependency_overrides.clear()


def test_update_admin_empty_payload():
    admin_user = {
        "id": 1,
        "user_type": "admin",
        "user": MagicMock(),
    }

    mock_db = MagicMock()

    def override_get_db():
        yield mock_db

    mock_db.query.return_value.filter.return_value.first.return_value = (
        MagicMock()
    )

    app.dependency_overrides[get_current_user] = lambda: admin_user
    app.dependency_overrides[get_db] = override_get_db

    try:
        response = client.put(
            "/api/admin/2",
            json={},
        )

        assert response.status_code == 400
        assert response.json()["detail"] == (
            "No fields provided for update"
        )

    finally:
        app.dependency_overrides.clear()