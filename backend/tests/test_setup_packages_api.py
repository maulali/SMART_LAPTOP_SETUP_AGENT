from datetime import datetime, timedelta, timezone
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_get_current_package_without_token():
    response = client.get("/api/setup-packages/current")

    assert response.status_code == 401


@patch("app.api.setup_packages.verify_package_token")
def test_get_current_package_invalid_token(mock_verify):
    from fastapi import HTTPException

    mock_verify.side_effect = HTTPException(
        status_code=401,
        detail="Invalid package token",
    )

    response = client.get(
        "/api/setup-packages/current",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


@patch("app.api.setup_packages.verify_package_token")
def test_get_current_package_success(mock_verify):
    from app.database.session import get_db

    package = MagicMock()
    package.id = 10
    package.employee_id = 5
    package.package_version = "1.0.0"
    package.expires_at = datetime.now(timezone.utc) + timedelta(days=7)

    employee = MagicMock()
    employee.id = 5
    employee.emp_id = "EMP005"
    employee.name = "Test Employee"
    employee.role = "Python Developer"
    employee.is_active = True

    software = MagicMock()
    software.id = 1
    software.software_name = "Python 3.11"
    software.winget_package_id = "Python.Python.3.11"
    software.version = "3.11"
    software.install_method = "winget"

    mock_db = MagicMock()
    mock_db.get.return_value = employee
    mock_db.scalars.return_value.all.return_value = [software]

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    mock_verify.return_value = package

    try:
        response = client.get(
            "/api/setup-packages/current",
            headers={"Authorization": "Bearer valid-token"},
        )

        assert response.status_code == 200

        data = response.json()

        assert data["package_id"] == 10
        assert data["package_version"] == "1.0.0"
        assert data["employee_id"] == 5
        assert data["emp_id"] == "EMP005"
        assert data["employee_name"] == "Test Employee"
        assert data["role"] == "Python Developer"

        assert len(data["software"]) == 1
        assert data["software"][0]["software_name"] == "Python 3.11"

    finally:
        app.dependency_overrides.clear()


@patch("app.api.setup_packages.verify_package_token")
def test_get_current_package_inactive_employee(mock_verify):
    from app.database.session import get_db

    package = MagicMock()
    package.employee_id = 5

    employee = MagicMock()
    employee.is_active = False

    mock_db = MagicMock()
    mock_db.get.return_value = employee

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    mock_verify.return_value = package

    try:
        response = client.get(
            "/api/setup-packages/current",
            headers={"Authorization": "Bearer valid-token"},
        )

        assert response.status_code == 401
        assert response.json()["detail"] == "Employee account is not active"

    finally:
        app.dependency_overrides.clear()


@patch("app.api.setup_packages.verify_package_token")
def test_get_current_package_without_active_software(mock_verify):
    from app.database.session import get_db

    package = MagicMock()
    package.employee_id = 5

    employee = MagicMock()
    employee.id = 5
    employee.is_active = True
    employee.role = "Python Developer"

    mock_db = MagicMock()
    mock_db.get.return_value = employee
    mock_db.scalars.return_value.all.return_value = []

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    mock_verify.return_value = package

    try:
        response = client.get(
            "/api/setup-packages/current",
            headers={"Authorization": "Bearer valid-token"},
        )

        assert response.status_code == 404
        assert response.json()["detail"] == (
            "No active software available for employee role"
        )

    finally:
        app.dependency_overrides.clear()
