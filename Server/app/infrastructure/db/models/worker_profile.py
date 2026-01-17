"""
WorkerProfile ORM model for internal personnel.
"""

from uuid import UUID, uuid4

from sqlalchemy import Boolean, Enum, ForeignKey, LargeBinary, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.common.enums import IdDocumentType
from app.infrastructure.db.base import Base, SoftDeleteMixin, TimestampMixin


class WorkerProfile(Base, TimestampMixin, SoftDeleteMixin):
    """
    Internal personnel profile.
    Used for SG lookup to distinguish internal workers from visitors.
    """

    __tablename__ = "worker_profiles"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    site_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("sites.id", ondelete="CASCADE"), index=True
    )

    # Basic info
    full_name: Mapped[str] = mapped_column(String(255), index=True)
    employee_id: Mapped[str | None] = mapped_column(String(50), index=True)  # Internal employee number

    # ID Document (encrypted like visitor)
    id_type: Mapped[IdDocumentType] = mapped_column(Enum(IdDocumentType))
    id_number_encrypted: Mapped[bytes] = mapped_column(LargeBinary)
    id_encryption_nonce: Mapped[bytes] = mapped_column(LargeBinary)
    id_encryption_version: Mapped[int] = mapped_column(default=1)

    # HMAC hash for lookup
    id_lookup_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    id_last4: Mapped[str] = mapped_column(String(4), index=True)

    # Branch/department
    branch_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("branches.id", ondelete="SET NULL"), index=True
    )
    department: Mapped[str | None] = mapped_column(String(255))
    job_title: Mapped[str | None] = mapped_column(String(255))

    # Contact
    phone: Mapped[str | None] = mapped_column(String(50))
    email: Mapped[str | None] = mapped_column(String(255))

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)

    # Photo reference
    photo_file_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("file_objects.id", ondelete="SET NULL")
    )

    # Notes
    notes: Mapped[str | None] = mapped_column(Text)

    # Relationships
    site = relationship("Site", back_populates="workers")
    branch = relationship("Branch")
