
import pytest
from pydantic import ValidationError

from app.schemas.employee import (
    EmployeeCreate,
    EmployeeActivation,
    EmployeeResponse,
)


def test_employee_create_valid_data():
    employee = EmployeeCreate(
        emp_id="EMP001",
        name="Rahul Sharma",
        email="rahul@example.com",
        role="Python Developer",
    )

    assert employee.emp_id == "EMP001"
    assert employee.email == "rahul@example.com"
    assert employee.role == "Python Developer"
    assert not hasattr(employee, "password")


def test_employee_create_invalid_email():
    with pytest.raises(ValidationError):
        EmployeeCreate(
            emp_id="EMP001",
            name="Rahul Sharma",
            email="invalid-email",
            role="Python Developer",
        )


def test_employee_activation_valid_data():
    activation = EmployeeActivation(
        activation_token="sample_activation_token",
        password="SecurePass123",
    )

    assert activation.activation_token == "sample_activation_token"
    assert activation.password == "SecurePass123"


def test_employee_activation_short_password():
    with pytest.raises(ValidationError):
        EmployeeActivation(
            activation_token="sample_activation_token",
            password="123",
        )


def test_employee_activation_missing_token():
    with pytest.raises(ValidationError):
        EmployeeActivation(
            activation_token="",
            password="SecurePass123",
        )


def test_employee_response_excludes_password_and_token():
    employee = EmployeeResponse(
        id=1,
        emp_id="EMP001",
        name="Rahul Sharma",
        email="rahul@example.com",
        role="Python Developer",
        is_active=False,
        created_at="2026-12-16T10:00:00",
    )

    response = employee.model_dump()

    assert "password" not in response
    assert "password_hash" not in response
    assert "activation_token" not in response
    assert "activation_token_hash" not in response
