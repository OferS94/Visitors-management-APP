"""
Domain value objects and type aliases.
"""

from datetime import datetime
from typing import Annotated, NewType
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field


# ============================================================================
# Type Aliases for Domain IDs
# ============================================================================

UserId = NewType("UserId", UUID)
SiteId = NewType("SiteId", UUID)
BranchId = NewType("BranchId", UUID)
VisitorId = NewType("VisitorId", UUID)
VisitId = NewType("VisitId", UUID)
VisitGroupId = NewType("VisitGroupId", UUID)
ApprovalId = NewType("ApprovalId", UUID)
WorkerId = NewType("WorkerId", UUID)
DeviceId = NewType("DeviceId", UUID)
FileId = NewType("FileId", UUID)
AuditEventId = NewType("AuditEventId", UUID)
OutboxEventId = NewType("OutboxEventId", UUID)


def generate_id() -> UUID:
    """Generate a new UUID."""
    return uuid4()


# ============================================================================
# Value Objects
# ============================================================================


class TimeWindow(BaseModel):
    """Represents a time window for visits."""

    model_config = ConfigDict(frozen=True)

    start: datetime
    end: datetime

    def __init__(self, start: datetime, end: datetime) -> None:
        if end <= start:
            raise ValueError("End time must be after start time")
        super().__init__(start=start, end=end)

    def contains(self, dt: datetime) -> bool:
        """Check if a datetime falls within this window."""
        return self.start <= dt <= self.end

    def is_expired(self, now: datetime | None = None) -> bool:
        """Check if this window has passed."""
        now = now or datetime.utcnow()
        return now > self.end

    @property
    def duration_minutes(self) -> int:
        """Get duration in minutes."""
        return int((self.end - self.start).total_seconds() / 60)


class EncryptedField(BaseModel):
    """Wrapper for encrypted field with metadata."""

    model_config = ConfigDict(frozen=True)

    ciphertext: bytes
    nonce: bytes  # For AES-GCM
    version: int = 1  # Encryption version for key rotation


class MaskedValue(BaseModel):
    """A value that can be displayed in masked form."""

    model_config = ConfigDict(frozen=True)

    full_value: str
    mask_pattern: str = "****{last4}"

    @property
    def masked(self) -> str:
        """Get masked representation."""
        if len(self.full_value) <= 4:
            return "****"
        return f"****{self.full_value[-4:]}"

    @property
    def last4(self) -> str:
        """Get last 4 characters."""
        return self.full_value[-4:] if len(self.full_value) >= 4 else self.full_value


class VehicleInfo(BaseModel):
    """Vehicle information for a visit."""

    model_config = ConfigDict(frozen=True)

    allowed: bool = False
    plate_number: str | None = None

    def __init__(self, allowed: bool = False, plate_number: str | None = None) -> None:
        if allowed and not plate_number:
            raise ValueError("Plate number required when vehicle is allowed")
        super().__init__(allowed=allowed, plate_number=plate_number)


# ============================================================================
# Pagination Types
# ============================================================================


class PaginationParams(BaseModel):
    """Pagination parameters."""

    page: Annotated[int, Field(ge=1)] = 1
    page_size: Annotated[int, Field(ge=1, le=100)] = 20

    @property
    def offset(self) -> int:
        """Calculate offset for database query."""
        return (self.page - 1) * self.page_size


class PaginatedResult[T](BaseModel):
    """Generic paginated result."""

    items: list[T]
    total: int
    page: int
    page_size: int

    @property
    def total_pages(self) -> int:
        """Calculate total number of pages."""
        return (self.total + self.page_size - 1) // self.page_size

    @property
    def has_next(self) -> bool:
        """Check if there's a next page."""
        return self.page < self.total_pages

    @property
    def has_previous(self) -> bool:
        """Check if there's a previous page."""
        return self.page > 1


# ============================================================================
# Audit Context
# ============================================================================


class AuditContext(BaseModel):
    """Context for audit logging."""

    actor_id: UserId
    actor_role: str
    site_id: SiteId | None = None
    ip_address: str | None = None
    device_id: DeviceId | None = None
    correlation_id: str | None = None


# ============================================================================
# Result Types
# ============================================================================


class OperationResult[T](BaseModel):
    """Result of a domain operation."""

    success: bool
    data: T | None = None
    error_code: str | None = None
    error_message: str | None = None

    @classmethod
    def ok(cls, data: T) -> "OperationResult[T]":
        """Create successful result."""
        return cls(success=True, data=data)

    @classmethod
    def fail(cls, code: str, message: str) -> "OperationResult[T]":
        """Create failed result."""
        return cls(success=False, error_code=code, error_message=message)
