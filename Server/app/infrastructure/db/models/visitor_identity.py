"""
Visitor Identity and Service Permission ORM models.
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, Date, DateTime, Enum, ForeignKey, LargeBinary, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.common.enums import IdDocumentType, VisitorKind
from app.infrastructure.db.base import Base, SoftDeleteMixin, TimestampMixin


class VisitorIdentity(Base, TimestampMixin, SoftDeleteMixin):
    """
    Represents a unique visitor identity.
    Contains encrypted PII and HMAC hash for lookup.
    """

    __tablename__ = "visitor_identities"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)

    # Basic info
    full_name: Mapped[str] = mapped_column(String(255), index=True)
    visitor_kind: Mapped[VisitorKind] = mapped_column(Enum(VisitorKind), index=True)

    # ID Document
    id_type: Mapped[IdDocumentType] = mapped_column(Enum(IdDocumentType))

    # Encrypted ID number (AES-GCM)
    # Storing ciphertext and nonce together for simplicity
    id_number_encrypted: Mapped[bytes] = mapped_column(LargeBinary)
    id_encryption_nonce: Mapped[bytes] = mapped_column(LargeBinary)
    id_encryption_version: Mapped[int] = mapped_column(default=1)  # For key rotation

    # HMAC hash for exact-match lookup (deterministic)
    id_lookup_hash: Mapped[str] = mapped_column(String(64), unique=True, index=True)

    # Last 4 digits (for partial search display)
    id_last4: Mapped[str] = mapped_column(String(4), index=True)

    # Optional contact (encrypted in future)
    phone: Mapped[str | None] = mapped_column(String(50))
    email: Mapped[str | None] = mapped_column(String(255))

    # Company/Organization (for service providers)
    company_name: Mapped[str | None] = mapped_column(String(255))

    # Photo references
    id_photo_front_file_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("file_objects.id", ondelete="SET NULL")
    )
    id_photo_back_file_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("file_objects.id", ondelete="SET NULL")
    )

    # Notes
    notes: Mapped[str | None] = mapped_column(Text)

    # Relationships
    visits = relationship("Visit", back_populates="visitor")
    service_permissions = relationship(
        "ServicePermission", back_populates="visitor", cascade="all, delete-orphan"
    )
    id_photo_front = relationship("FileObject", foreign_keys=[id_photo_front_file_id])
    id_photo_back = relationship("FileObject", foreign_keys=[id_photo_back_file_id])


class ServicePermission(Base, TimestampMixin):
    """
    Time-bounded permission for SERVICE_PROVIDER visitors.
    Allows recurring access within a validity period.
    """

    __tablename__ = "service_permissions"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    visitor_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True),
        ForeignKey("visitor_identities.id", ondelete="CASCADE"),
        index=True,
    )
    site_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("sites.id", ondelete="CASCADE"), index=True
    )

    # Validity period
    valid_from: Mapped[datetime] = mapped_column(DateTime, index=True)
    valid_until: Mapped[datetime] = mapped_column(DateTime, index=True)

    # Scope
    allowed_branches: Mapped[str | None] = mapped_column(Text)  # JSON array of branch IDs, or null for all

    # Purpose/reason
    purpose: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)

    # Approval
    approved_by_user_id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), ForeignKey("users.id"))
    approved_at: Mapped[datetime] = mapped_column(DateTime)

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime)
    revoked_by_user_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))
    revoked_reason: Mapped[str | None] = mapped_column(String(255))

    # Relationships
    visitor = relationship("VisitorIdentity", back_populates="service_permissions")

    @property
    def is_valid(self) -> bool:
        """Check if permission is currently valid."""
        if not self.is_active or self.revoked_at is not None:
            return False
        now = datetime.utcnow()
        return self.valid_from <= now <= self.valid_until

    @property
    def is_expired(self) -> bool:
        """Check if permission has expired."""
        return datetime.utcnow() > self.valid_until
