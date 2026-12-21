from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.admin import Admin
from app.security.password import hash_password


def create_admin(
    db: Session,
    name: str,
    email: str,
    password: str,
):
    normalized_email = email.strip().lower()

    existing_admin = (
        db.query(Admin)
        .filter(Admin.email == normalized_email)
        .first()
    )

    if existing_admin:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Admin with this email already exists",
        )

    new_admin = Admin(
        name=name.strip(),
        email=normalized_email,
        password_hash=hash_password(password),
        is_active=True,
    )

    try:
        db.add(new_admin)
        db.commit()
        db.refresh(new_admin)
        return new_admin

    except Exception:
        db.rollback()
        raise




def get_all_admins(db: Session):
    admins = (
        db.query(Admin)
        .order_by(Admin.id.asc())
        .all()
    )

    return {
        "admins": admins,
        "total": len(admins),
    }

def get_admin_by_id(db: Session, admin_id: int):
    admin = (
        db.query(Admin)
        .filter(Admin.id == admin_id)
        .first()
    )

    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin not found",
        )

    return admin




def update_admin(
    db: Session,
    admin_id: int,
    update_data: dict,
):
    admin = (
        db.query(Admin)
        .filter(Admin.id == admin_id)
        .first()
    )

    if admin is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Admin not found",
        )

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update",
        )

    if any(value is None for value in update_data.values()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Update fields cannot be null",
        )

    if "email" in update_data:
        normalized_email = update_data["email"].strip().lower()

        existing_admin = (
            db.query(Admin)
            .filter(
                Admin.email == normalized_email,
                Admin.id != admin_id,
            )
            .first()
        )

        if existing_admin:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Admin with this email already exists",
            )

        update_data["email"] = normalized_email

    if "name" in update_data:
        update_data["name"] = update_data["name"].strip()

    try:
        for field, value in update_data.items():
            setattr(admin, field, value)

        db.commit()
        db.refresh(admin)
        return admin

    except Exception:
        db.rollback()
        raise