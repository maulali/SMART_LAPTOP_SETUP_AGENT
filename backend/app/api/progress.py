from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy import select,func
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models.employee import Employee
from app.models.progress import InstallationProgress
from app.security.auth import require_admin
from app.schemas.progress import (
    ProgressUpdateRequest,
    ProgressUpdateResponse,
)
from app.services.progress_update_service import update_installation_progress
from app.services.setup_package_service import verify_package_token


router = APIRouter(
    prefix="/progress",
    tags=["Installation Progress"],
)

security = HTTPBearer()


# Admin API: Get employee installation progress
@router.get("/{employee_id}")
def get_employee_progress(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    employee = db.get(Employee, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    rows = db.scalars(
        select(InstallationProgress).where(
            InstallationProgress.employee_id == employee_id
        )
    ).all()

    return {
        "employee_id": employee.id,
        "employee_name": employee.name,
        "role": employee.role,
        "total_software": len(rows),
        "progress": [
            {
                "id": item.id,
                "software_id": item.software_id,
                "is_skipped": item.is_skipped,
                "status": item.status,
		"retry_count": item.retry_count,
        	"error_message": item.error_message,
		"started_at": item.started_at,
		"last_attempt_at": item.last_attempt_at,
		"completed_at": item.completed_at,
		"updated_at": item.updated_at,
            }
            for item in rows
        ],
    }


# Installer API: Update installation progress
@router.post(
    "/update",
    response_model=ProgressUpdateResponse,
)
def update_progress_api(
    payload: ProgressUpdateRequest,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
):
    package = verify_package_token(
        db=db,
        raw_token=credentials.credentials,
    )

    progress = update_installation_progress(
        db=db,
        employee_id=package.employee_id,
        software_id=payload.software_id,
        new_status=payload.status,
        is_skipped=payload.is_skipped,
        error_message=payload.error_message,
    )

    return progress



# Admin API: Get employee progress summary
@router.get("/summary/{employee_id}")
def get_employee_progress_summary(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user: dict = Depends(require_admin),
):
    employee = db.get(Employee, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Employee not found",
        )

    rows = db.scalars(
        select(InstallationProgress).where(
            InstallationProgress.employee_id == employee_id
        )
    ).all()

    total = len(rows)

    completed = sum(1 for item in rows if item.status == "completed")
    failed = sum(1 for item in rows if item.status == "failed")
    pending = sum(1 for item in rows if item.status == "pending")
    started = sum(1 for item in rows if item.status == "started")
    skipped = sum(1 for item in rows if item.is_skipped)

    if total == 0:
        overall_status = "no_software"
    elif completed == total:
        overall_status = "completed"
    elif completed == 0 and failed == 0 and started == 0:
        overall_status = "pending"
    else:
        overall_status = "in_progress"

    return {
        "employee_id": employee.id,
        "employee_name": employee.name,
        "role": employee.role,
        "total_software": total,
        "completed": completed,
        "failed": failed,
        "pending": pending,
        "started": started,
        "skipped": skipped,
        "overall_status": overall_status,
    }