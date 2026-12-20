from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.progress import InstallationProgress
from app.models.role_software_mapping import RoleSoftwareMapping
from app.models.software import Software
from app.models.employee import Employee


def initialize_employee_progress(
    db: Session,
    employee_id: int,
):
    employee = db.get(Employee, employee_id)

    if employee is None:
        return None

    mappings = db.scalars(
        select(RoleSoftwareMapping).where(
            RoleSoftwareMapping.role == employee.role
        )
    ).all()

    created_records = []

    try:
        for mapping in mappings:

            software = db.get(Software, mapping.software_id)

            if software is None or not software.is_active:
                continue

            existing = db.scalar(
                select(InstallationProgress).where(
                    InstallationProgress.employee_id == employee_id,
                    InstallationProgress.software_id == mapping.software_id,
                )
            )

            if existing:
                continue

            progress = InstallationProgress(
                employee_id=employee_id,
                software_id=mapping.software_id,
                is_skipped=False,
                status="pending",
                retry_count=0,
            )

            db.add(progress)
            created_records.append(progress)

        db.commit()

        for record in created_records:
            db.refresh(record)

        return created_records

    except Exception:
        db.rollback()
        raise