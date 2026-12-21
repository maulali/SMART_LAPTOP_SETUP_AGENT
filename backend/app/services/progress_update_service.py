
from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.progress import InstallationProgress


ALLOWED_STATUSES = {"started", "completed", "failed"}
MAX_RETRIES = 3

VALID_TRANSITIONS = {
    "pending": {"started", "completed"},
    "started": {"completed", "failed"},
    "failed": {"started"},
    "completed": set(),
}


def update_installation_progress(
    db: Session,
    employee_id: int,
    software_id: int,
    new_status: str,
    is_skipped: bool = False,
    error_message: str | None = None,
):
    if new_status not in ALLOWED_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid installation status",
        )

    if is_skipped and new_status != "completed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Skipped software must have completed status",
        )

    if error_message and new_status != "failed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Error message is only allowed for failed installations",
        )

    progress = db.scalar(
        select(InstallationProgress).where(
            InstallationProgress.employee_id == employee_id,
            InstallationProgress.software_id == software_id,
        )
    )

    if progress is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Progress record not found",
        )

    if new_status not in VALID_TRANSITIONS.get(progress.status, set()):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status transition: {progress.status} -> {new_status}",
        )

    if new_status == "started":
        if progress.status == "failed" and progress.retry_count >= MAX_RETRIES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum retry limit reached",
            )

        now = datetime.now(timezone.utc)

        if progress.started_at is None:
            progress.started_at = now

        progress.last_attempt_at = now
        progress.error_message = None

    elif new_status == "failed":
        if progress.retry_count >= MAX_RETRIES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Maximum retry limit reached",
            )

        progress.retry_count += 1
        progress.error_message = error_message.strip() if error_message else None

    elif new_status == "completed":
        progress.completed_at = datetime.now(timezone.utc)
        progress.error_message = None

    progress.status = new_status
    progress.is_skipped = is_skipped

    try:
        db.commit()
        db.refresh(progress)
        return progress

    except Exception:
        db.rollback()
        raise
