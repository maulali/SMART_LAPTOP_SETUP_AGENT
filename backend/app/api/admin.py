from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.security.auth import require_admin
from app.schemas.admin import (
    AdminCreateRequest,
    AdminCreateResponse,
)
from app.services.admin_service import create_admin


router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
)


@router.post(
    "/create",
    response_model=AdminCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_admin(
    payload: AdminCreateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    admin = create_admin(
        db=db,
        name=payload.name,
        email=str(payload.email),
        password=payload.password,
    )

    return admin


@router.get("/profile")
def admin_profile(
    current_user: dict = Depends(require_admin),
):
    admin = current_user["user"]

    return {
        "message": "Admin authentication successful",
        "admin_id": admin.id,
        "name": admin.name,
        "email": admin.email,
        "user_type": current_user["user_type"],
    }