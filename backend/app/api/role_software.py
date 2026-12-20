from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.role_software import (
    RoleSoftwareMappingCreate,
    RoleSoftwareMappingResponse,
)
from app.services.role_software_service import (
    create_role_software_mapping,
    get_role_software_mappings,
)
from app.security.auth import require_admin


router = APIRouter(
    prefix="/api/role-software",
    tags=["Role Software Mapping"],
)


@router.post(
    "/",
    response_model=RoleSoftwareMappingResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_role_software_mapping(
    mapping_data: RoleSoftwareMappingCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    result = create_role_software_mapping(db, mapping_data)

    if result == "duplicate":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This software is already mapped to this role",
        )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Software not found or inactive",
        )

    return result


@router.get(
    "/{role}",
    response_model=list[RoleSoftwareMappingResponse],
)
def list_role_software_mappings(
    role: str,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    return get_role_software_mappings(db, role)