from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.role_software_mapping import RoleSoftwareMapping
from app.models.software import Software
from app.schemas.role_software import RoleSoftwareMappingCreate


def create_role_software_mapping(
    db: Session,
    mapping_data: RoleSoftwareMappingCreate,
):
    software = db.get(Software, mapping_data.software_id)

    if not software or not software.is_active:
        return None

    existing = db.scalar(
        select(RoleSoftwareMapping).where(
            RoleSoftwareMapping.role == mapping_data.role,
            RoleSoftwareMapping.software_id == mapping_data.software_id,
        )
    )

    if existing:
        return "duplicate"

    mapping = RoleSoftwareMapping(
        role=mapping_data.role,
        software_id=mapping_data.software_id,
        is_required=mapping_data.is_required,
    )

    db.add(mapping)
    db.commit()
    db.refresh(mapping)

    return mapping


def get_role_software_mappings(db: Session, role: str):
    return db.scalars(
        select(RoleSoftwareMapping)
        .where(RoleSoftwareMapping.role == role)
        .order_by(RoleSoftwareMapping.software_id)
    ).all()