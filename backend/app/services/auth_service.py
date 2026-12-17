
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.admin import Admin
from app.models.employee import Employee
from app.security.password import verify_password
from app.security.token import create_access_token


def authenticate_user(
    db: Session,
    email: str,
    password: str,
    user_type: str,
) -> dict:
    """
    Authenticate an admin or employee and generate JWT.
    """

    # 1. Identify account type
    if user_type == "admin":
        user = db.query(Admin).filter(
            Admin.email == email
        ).first()

    elif user_type == "employee":
        user = db.query(Employee).filter(
            Employee.email == email
        ).first()

    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid account type",
        )

    # 2. Check account existence and active status
    if user is None or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # 3. Verify password
    if not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )

    # 4. Generate JWT token
    access_token = create_access_token(
        user_id=str(user.id),
        user_type=user_type,
    )

    # 5. Return safe login response
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "user_type": user_type,
    }
