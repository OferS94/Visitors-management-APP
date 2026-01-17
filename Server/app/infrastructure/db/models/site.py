"""
Site and Branch ORM models.
"""

from uuid import UUID, uuid4

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.base import Base, SoftDeleteMixin, TimestampMixin


class Site(Base, TimestampMixin, SoftDeleteMixin):
    """
    A physical facility/site.
    All data is scoped to a site for multi-tenancy.
    """

    __tablename__ = "sites"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic info
    name: Mapped[str] = mapped_column(String(255), unique=True)
    code: Mapped[str] = mapped_column(String(50), unique=True, index=True)  # Short code for reference
    description: Mapped[str | None] = mapped_column(Text)

    # Location
    address: Mapped[str | None] = mapped_column(Text)
    city: Mapped[str | None] = mapped_column(String(100))
    region: Mapped[str | None] = mapped_column(String(100))
    country: Mapped[str] = mapped_column(String(100), default="Israel")
    timezone: Mapped[str] = mapped_column(String(50), default="Asia/Jerusalem")

    # Configuration
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    cc_approval_required_default: Mapped[bool] = mapped_column(Boolean, default=True)

    # Retention policies (override defaults)
    photo_retention_hours: Mapped[int | None] = mapped_column(Integer)

    # Relationships
    branches = relationship("Branch", back_populates="site", cascade="all, delete-orphan")
    users = relationship("User", back_populates="site")
    visits = relationship("Visit", back_populates="site")
    workers = relationship("WorkerProfile", back_populates="site")


class Branch(Base, TimestampMixin, SoftDeleteMixin):
    """
    A department/branch within a site.
    Visits are associated with branches.
    """

    __tablename__ = "branches"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    site_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("sites.id", ondelete="CASCADE"), index=True
    )

    # Basic info
    name: Mapped[str] = mapped_column(String(255))
    code: Mapped[str] = mapped_column(String(50), index=True)  # Branch code within site
    description: Mapped[str | None] = mapped_column(Text)

    # Contact
    phone: Mapped[str | None] = mapped_column(String(50))
    email: Mapped[str | None] = mapped_column(String(255))

    # Location within site
    building: Mapped[str | None] = mapped_column(String(100))
    floor: Mapped[str | None] = mapped_column(String(20))

    # Configuration
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    # Escalation settings
    default_approver_user_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    backup_approver_user_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    approval_timeout_minutes: Mapped[int] = mapped_column(Integer, default=30)

    # Relationships
    site = relationship("Site", back_populates="branches")
    users = relationship("User", back_populates="branch")
    visits = relationship("Visit", back_populates="branch")
