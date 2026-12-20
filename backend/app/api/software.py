from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.software import SoftwareCreate, SoftwareResponse
from app.services.software_service import create_software, get_all_software
from app.security.auth import require_admin


router = APIRouter(
    prefix="/api/software",
    tags=["Software Management"],
)


@router.post(
    "/",
    response_model=SoftwareResponse,
    status_code=status.HTTP_201_CREATED,
)
def add_software(
    software_data: SoftwareCreate,
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    software = create_software(db, software_data)

    if software is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Software already exists",
        )

    return software


@router.get(
    "/",
    response_model=list[SoftwareResponse],
)
def list_software(
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    return get_all_software(db)
