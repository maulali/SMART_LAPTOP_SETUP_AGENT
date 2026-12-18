
import hashlib
import secrets
import hmac
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.schemas.employee import EmployeeCreate
from app.security.password import hash_password


ACTIVATION_TOKEN_EXPIRE_HOURS = 24


def create_employee(
    db: Session,
    employee_data: EmployeeCreate,
) -> dict:

    existing_emp_id = db.query(Employee).filter(
        Employee.emp_id == employee_data.emp_id
    ).first()

    if existing_emp_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Employee ID already exists",
        )

    existing_email = db.query(Employee).filter(
        Employee.email == str(employee_data.email)
    ).first()

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered",
        )

    # Generate a secure one-time activation token
    activation_token = secrets.token_urlsafe(32)

    # Store only the SHA-256 hash in database
    activation_token_hash = hashlib.sha256(
        activation_token.encode("utf-8")
    ).hexdigest()

    activation_expires_at = datetime.now(timezone.utc) + timedelta(
        hours=ACTIVATION_TOKEN_EXPIRE_HOURS
    )

    # Generate an undisclosed temporary password hash.
    # Employee will set their actual password during activation.
    temporary_password = secrets.token_urlsafe(48)

    employee = Employee(
        emp_id=employee_data.emp_id,
        name=employee_data.name,
        email=str(employee_data.email),
        password_hash=hash_password(temporary_password),
        role=employee_data.role,
        is_active=False,
        activation_token_hash=activation_token_hash,
        activation_expires_at=activation_expires_at,
    )

    try:
        db.add(employee)
        db.commit()
        db.refresh(employee)

        return {
            "id": employee.id,
            "emp_id": employee.emp_id,
            "name": employee.name,
            "email": employee.email,
            "role": employee.role,
            "is_active": employee.is_active,
            "activation_token": activation_token,
            "activation_expires_at": activation_expires_at,
        }

    except Exception:
        db.rollback()
        raise




def activate_employee(
    db: Session,
    activation_token: str,
    password: str,
) -> dict:

    # Hash the received token
    token_hash = hashlib.sha256(
        activation_token.encode("utf-8")
    ).hexdigest()

    # Find employee using token hash
    employee = db.query(Employee).filter(
        Employee.activation_token_hash == token_hash
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or already used activation token",
        )

    # Verify token expiry
    current_time = datetime.now(timezone.utc)

    if (
        employee.activation_expires_at is None
        or employee.activation_expires_at <= current_time
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Activation token has expired",
        )

    if employee.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Employee account is already activated",
        )

    try:
        # Set employee's actual password
        employee.password_hash = hash_password(password)

        # Activate employee account
        employee.is_active = True

        # Invalidate activation token permanently
        employee.activation_token_hash = None
        employee.activation_expires_at = None

        db.commit()
        db.refresh(employee)

        return {
            "message": "Employee account activated successfully",
            "emp_id": employee.emp_id,
            "email": employee.email,
            "is_active": employee.is_active,
        }

    except Exception:
        db.rollback()
        raise
