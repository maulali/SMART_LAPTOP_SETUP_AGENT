from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.software import Software
from app.schemas.software import SoftwareCreate


def create_software(db: Session, software_data: SoftwareCreate):
    existing = db.scalar(
        select(Software).where(
            Software.software_name == software_data.software_name
        )
    )

    if existing:
        return None

    software = Software(
        software_name=software_data.software_name,
        winget_package_id=software_data.winget_package_id,
        version=software_data.version,
        install_method=software_data.install_method,
    )

    db.add(software)
    db.commit()
    db.refresh(software)

    return software


def get_all_software(db: Session):
    return db.scalars(
        select(Software).order_by(Software.id)
    ).all()
