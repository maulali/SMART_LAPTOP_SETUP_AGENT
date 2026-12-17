
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class RoleSoftwareMapping(Base):
    __tablename__ = "role_software_mapping"

    __table_args__ = (
        UniqueConstraint(
            "role",
            "software_id",
            name="uq_role_software_mapping",
        ),
    )

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True,
    )

    role: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        index=True,
    )

    software_id: Mapped[int] = mapped_column(
        ForeignKey("software_master.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    is_required: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
