"""
FileObject ORM model for tracking files in S3.
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.common.enums import FileStatus, FileType
from app.infrastructure.db.base import Base, TimestampMixin


class FileObject(Base, TimestampMixin):
    """
    Tracks files stored in S3.
    Handles lifecycle from upload to deletion.
    """

    __tablename__ = "file_objects"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)

    # S3 location
    bucket: Mapped[str] = mapped_column(String(255))
    object_key: Mapped[str] = mapped_column(String(500), unique=True, index=True)

    # File info
    file_type: Mapped[FileType] = mapped_column(Enum(FileType))
    content_type: Mapped[str] = mapped_column(String(100))  # MIME type
    file_size_bytes: Mapped[int | None] = mapped_column(Integer)
    original_filename: Mapped[str | None] = mapped_column(String(255))

    # Integrity
    checksum_sha256: Mapped[str | None] = mapped_column(String(64))

    # Status
    status: Mapped[FileStatus] = mapped_column(
        Enum(FileStatus), default=FileStatus.PENDING_UPLOAD, index=True
    )

    # Lifecycle
    uploaded_at: Mapped[datetime | None] = mapped_column(DateTime)
    uploaded_by_user_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)

    # Attachment (what is this file attached to)
    attached_to_type: Mapped[str | None] = mapped_column(String(50))  # visitor, visit, worker
    attached_to_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)
    attached_at: Mapped[datetime | None] = mapped_column(DateTime)

    # Retention
    expires_at: Mapped[datetime | None] = mapped_column(DateTime, index=True)
    marked_for_deletion_at: Mapped[datetime | None] = mapped_column(DateTime)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime)

    # Site scoping
    site_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)

    @property
    def is_expired(self) -> bool:
        """Check if file has passed its expiry date."""
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at

    @property
    def can_be_deleted(self) -> bool:
        """Check if file can be deleted (expired or marked)."""
        return self.is_expired or self.marked_for_deletion_at is not None

    def calculate_expiry(self, retention_hours: int) -> datetime:
        """Calculate expiry timestamp from now."""
        from datetime import timedelta

        base_time = self.attached_at or self.uploaded_at or datetime.utcnow()
        return base_time + timedelta(hours=retention_hours)
