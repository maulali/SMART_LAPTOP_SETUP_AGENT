
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base


class Software(Base):
    __tablename__ = "software_master"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        index=True
    )

    software_name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        nullable=False
    )

    winget_package_id: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    version: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    install_method: Mapped[str] = mapped_column(
        String(50),
        default="winget",
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
