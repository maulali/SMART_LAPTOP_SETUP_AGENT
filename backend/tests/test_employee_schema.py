import pytest
from pydantic import ValidationError

from app.schemas.employee import EmployeeCreate, EmployeeResponse


def test_employee_create_valid_data():
    employee = EmployeeCreate(
        emp_id="EMP001",
        name="Rahul Sharma",
        email="rahul@example.com",
        password="SecurePass123",
        role="Python Developer",
    )

    assert employee.emp_id == "EMP001"
    assert employee.email == "rahul@example.com"
    assert employee.role == "Python Developer"


def test_employee_create_invalid_email():
    with pytest.raises(ValidationError):
        EmployeeCreate(
            emp_id="EMP001",
            name="Rahul Sharma",
            email="invalid-email",
            password="SecurePass123",
            role="Python Developer",
        )


def test_employee_create_short_password():
    with pytest.raises(ValidationError):
        EmployeeCreate(
            emp_id="EMP001",
            name="Rahul Sharma",
            email="rahul@example.com",
            password="123",
            role="Python Developer",
        )


def test_employee_response_excludes_password():
    employee = EmployeeResponse(
        id=1,
        emp_id="EMP001",
        name="Rahul Sharma",
        email="rahul@example.com",
        role="Python Developer",
        is_active=True,
        created_at="2026-12-16T10:00:00",
    )

    assert "password" not in employee.model_dump()
    assert "password_hash" not in employee.model_dump()