"""
User ORM model.
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.common.enums import DeviceStatus, DeviceType, UserRole
from app.infrastructure.db.base import Base, SoftDeleteMixin, TimestampMixin


class User(Base, TimestampMixin, SoftDeleteMixin):
    """User account model."""

    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    username: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))

    # Profile
    full_name: Mapped[str] = mapped_column(String(255))
    phone: Mapped[str | None] = mapped_column(String(50))

    # Role and permissions
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), index=True)

    # Site scoping (null for SUPER_ADMIN and CENTRAL_COMMAND)
    site_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("sites.id"), index=True
    )

    # Branch association (for APPROVER, REQUESTER, SG)
    branch_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("branches.id"), index=True
    )

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime)

    # MFA (optional for MVP)
    mfa_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    mfa_secret: Mapped[str | None] = mapped_column(String(255))

    # Relationships
    site = relationship("Site", back_populates="users")
    branch = relationship("Branch", back_populates="users")
    devices = relationship("UserDevice", back_populates="user", cascade="all, delete-orphan")
    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")


class UserDevice(Base, TimestampMixin):
    """Registered device for a user (especially for SG device binding)."""

    __tablename__ = "user_devices"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )

    # Device info
    device_id: Mapped[str] = mapped_column(String(255), index=True)  # Client-provided device ID
    device_type: Mapped[DeviceType] = mapped_column(Enum(DeviceType))
    device_name: Mapped[str | None] = mapped_column(String(255))  # e.g., "iPhone 15 Pro"
    device_fingerprint: Mapped[str | None] = mapped_column(Text)  # Additional binding info

    # Status
    status: Mapped[DeviceStatus] = mapped_column(Enum(DeviceStatus), default=DeviceStatus.ACTIVE)

    # Enrollment
    enrolled_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    enrolled_by_user_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))  # Admin who enrolled
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime)
    revoked_reason: Mapped[str | None] = mapped_column(String(255))

    # Relationships
    user = relationship("User", back_populates="devices")


class RefreshToken(Base, TimestampMixin):
    """Refresh token for JWT rotation."""

    __tablename__ = "refresh_tokens"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )

    # Token info
    token_hash: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    device_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("user_devices.id", ondelete="SET NULL")
    )

    # Lifecycle
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime)
    revoked_reason: Mapped[str | None] = mapped_column(String(255))

    # Tracking
    issued_ip: Mapped[str | None] = mapped_column(String(45))  # IPv6 max length
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime)

    # Relationships
    user = relationship("User", back_populates="refresh_tokens")

    @property
    def is_valid(self) -> bool:
        """Check if token is still valid."""
        if self.revoked_at is not None:
            return False
        return datetime.utcnow() < self.expires_at
