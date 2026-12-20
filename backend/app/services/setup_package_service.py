
import hashlib
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.employee import Employee
from app.models.role_software_mapping import RoleSoftwareMapping
from app.models.setup_package import SetupPackage
from app.models.software import Software
from app.services.progress_service import initialize_employee_progress


PACKAGE_VERSION = "1.0.0"
PACKAGE_EXPIRE_DAYS = 7


def create_setup_package(db: Session, employee_id: int):

    employee = db.get(Employee, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Employee account is not active",
        )

    mappings = db.scalars(
        select(RoleSoftwareMapping).where(
            RoleSoftwareMapping.role == employee.role
        )
    ).all()

    if not mappings:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No software mapped to employee role",
        )

    software_ids = [mapping.software_id for mapping in mappings]

    software_list = db.scalars(
        select(Software).where(
            Software.id.in_(software_ids),
            Software.is_active.is_(True),
        )
    ).all()

    if not software_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active software available for employee role",
        )

    raw_token = secrets.token_urlsafe(32)

    token_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    expires_at = datetime.now(timezone.utc) + timedelta(
        days=PACKAGE_EXPIRE_DAYS
    )

    package = SetupPackage(
        employee_id=employee.id,
        package_version=PACKAGE_VERSION,
        package_file_reference="pending",
        token_hash=token_hash,
        status="created",
        expires_at=expires_at,
    )

    try:
        db.add(package)
        db.commit()
        db.refresh(package)

        initialize_employee_progress(
            db=db,
            employee_id=employee.id,
        )

    except Exception:
        db.rollback()
        raise

    return {
        "package": package,
        "package_token": raw_token,
        "employee": employee,
        "software": software_list,
    }


def verify_package_token(
    db: Session,
    raw_token: str,
):
    token_hash = hashlib.sha256(
        raw_token.encode("utf-8")
    ).hexdigest()

    package = db.scalar(
        select(SetupPackage).where(
            SetupPackage.token_hash == token_hash
        )
    )

    if package is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid package token",
        )

    expires_at = package.expires_at

    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)

    if expires_at <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Package token has expired",
        )

    if package.status != "created":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Package is not active",
        )

    return package