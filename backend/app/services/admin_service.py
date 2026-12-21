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
