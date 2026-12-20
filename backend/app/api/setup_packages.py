from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.security.auth import require_admin
from app.services.setup_package_service import create_setup_package
from app.schemas.setup_package import (
    SetupPackageCreateResponse,
    SoftwareInPackageResponse,
)


router = APIRouter(
    prefix="/setup-packages",
    tags=["Setup Packages"],
)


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