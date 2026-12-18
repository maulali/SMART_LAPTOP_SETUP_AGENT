
from fastapi import APIRouter, Depends

from app.security.auth import require_admin

router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
)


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
