
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
import jwt

from app.database.session import get_db
from app.models.admin import Admin
from app.models.employee import Employee
from app.security.token import verify_access_token


# Read JWT token from Authorization header
security = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    """
    Verify JWT and confirm that the account exists and is active.
    """

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token is required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    try:
        payload = verify_access_token(credentials.credentials)

        user_id = int(payload["sub"])
        user_type = payload["user_type"]

    except (jwt.InvalidTokenError, ValueError, KeyError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if user_type == "admin":
        user = db.query(Admin).filter(
            Admin.id == user_id,
            Admin.is_active.is_(True),
        ).first()

    elif user_type == "employee":
        user = db.query(Employee).filter(
            Employee.id == user_id,
            Employee.is_active.is_(True),
        ).first()

    else:
        user = None

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found or inactive",
        )

    return {
        "id": user.id,
        "user_type": user_type,
        "user": user,
    }


def require_admin(
    current_user: dict = Depends(get_current_user),
):
    """
    Allow only authenticated admins.
    """

    if current_user["user_type"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )

    return current_user


def require_employee(
    current_user: dict = Depends(get_current_user),
):
    """
    Allow only authenticated employees.
    """

    if current_user["user_type"] != "employee":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Employee access required",
        )

    return current_user
