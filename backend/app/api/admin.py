from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.schemas.admin import AdminListResponse
from app.services.admin_service import get_all_admins
from app.services.admin_service import update_admin
from app.services.admin_service import get_admin_by_id

from app.database.session import get_db
from app.security.auth import require_admin
from app.schemas.admin import (
    AdminCreateRequest,
    AdminCreateResponse,
    AdminUpdateRequest,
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


@router.get(
    "/",
    response_model=AdminListResponse,
)
def list_admins(
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    return get_all_admins(db)



@router.get("/{admin_id}", response_model=AdminCreateResponse)
def get_admin(
    admin_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin),
):


    return get_admin_by_id(db=db, admin_id=admin_id)



@router.put(
    "/{admin_id}",
    response_model=AdminCreateResponse,
)
def update_existing_admin(
    admin_id: int,
    payload: AdminUpdateRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    update_data = payload.model_dump(exclude_unset=True)

    admin = update_admin(
        db=db,
        admin_id=admin_id,
        update_data=update_data,
    )

    return admin

