from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.employee import Employee
from app.models.role_software_mapping import RoleSoftwareMapping
from app.models.software import Software
from app.security.auth import require_admin
from app.services.setup_package_service import (
    create_setup_package,
    verify_package_token,
)
from app.schemas.setup_package import (
    SetupPackageCreateResponse,
    InstallerPackageDetailsResponse,
    SoftwareInPackageResponse,
)


router = APIRouter(
    prefix="/setup-packages",
    tags=["Setup Packages"],
)

security = HTTPBearer()


@router.post(
    "/{employee_id}",
    response_model=SetupPackageCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_setup_package_api(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    result = create_setup_package(
        db=db,
        employee_id=employee_id,
    )

    return {
        "package": result["package"],
        "package_token": result["package_token"],
        "employee_id": result["employee"].id,
        "employee_name": result["employee"].name,
        "role": result["employee"].role,
        "software": [
            SoftwareInPackageResponse.model_validate(item)
            for item in result["software"]
        ],
    }


@router.get(
    "/current",
    response_model=InstallerPackageDetailsResponse,
)
def get_current_installer_package(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    package = verify_package_token(
        db=db,
        raw_token=credentials.credentials,
    )

    employee = db.get(Employee, package.employee_id)

    if employee is None or not employee.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Employee account is not active",
        )

    mappings = db.scalars(
        select(RoleSoftwareMapping).where(
            RoleSoftwareMapping.role == employee.role
        )
    ).all()

    software_ids = [mapping.software_id for mapping in mappings]

    software_list = []

    if software_ids:
        software_list = db.scalars(
            select(Software).where(
                Software.id.in_(software_ids),
                Software.is_active.is_(True),
            )
        ).all()

    if not software_list:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No active software available for employee role",
        )

    return {
        "package_id": package.id,
        "package_version": package.package_version,
        "employee_id": employee.id,
        "emp_id": employee.emp_id,
        "employee_name": employee.name,
        "role": employee.role,
        "expires_at": package.expires_at,
        "software": [
            SoftwareInPackageResponse.model_validate(item)
            for item in software_list
        ],
    }
