"""
Domain enumerations.
"""

from enum import Enum, auto


class StrEnum(str, Enum):
    """String enum base class for compatibility with Pydantic/FastAPI."""

    def _generate_next_value_(name: str, start: int, count: int, last_values: list) -> str:  # type: ignore
        return name.upper()


# ============================================================================
# User / Auth Enums
# ============================================================================


class UserRole(StrEnum):
    """User roles in the system."""

    SUPER_ADMIN = auto()  # System-wide admin (Anthropic internal)
    CENTRAL_COMMAND = auto()  # CC dashboard user - global view
    SITE_ADMIN = auto()  # Site manager - single site scope
    APPROVER = auto()  # Can approve/deny visits
    REQUESTER = auto()  # Can request visits
    SECURITY_GUARD = auto()  # SG - check-in, entry grant


class DeviceType(StrEnum):
    """Types of devices that can be registered."""

    SG_MOBILE = auto()  # Security guard dedicated device
    APPROVER_MOBILE = auto()  # Approver/requester mobile
    WEB_BROWSER = auto()  # Desktop web access


class DeviceStatus(StrEnum):
    """Device registration status."""

    ACTIVE = auto()
    REVOKED = auto()
    EXPIRED = auto()


# ============================================================================
# Visitor Enums
# ============================================================================


class VisitorKind(StrEnum):
    """Type of visitor."""

    ONE_TIME = auto()  # Single visit
    SERVICE_PROVIDER = auto()  # Recurring with time-bounded permission


class IdDocumentType(StrEnum):
    """Types of ID documents."""

    NATIONAL_ID = auto()
    PASSPORT = auto()
    DRIVERS_LICENSE = auto()
    MILITARY_ID = auto()
    OTHER = auto()


# ============================================================================
# Visit Enums
# ============================================================================


class VisitStatus(StrEnum):
    """Visit lifecycle status."""

    SCHEDULED = auto()  # Visit created, pending arrival
    ARRIVED = auto()  # Visitor checked in by SG
    ENTRY_GRANTED = auto()  # Entry approved and visitor admitted
    DENIED = auto()  # Entry denied
    EXPIRED = auto()  # Arrival window passed without check-in
    CANCELLED = auto()  # Visit cancelled before arrival


class CCStatus(StrEnum):
    """Central Command approval status (informational only)."""

    NOT_REQUIRED = auto()  # CC approval not needed
    PENDING = auto()  # Awaiting CC review
    APPROVED = auto()  # CC approved
    REJECTED = auto()  # CC rejected (still informational)
    EXPIRED = auto()  # CC decision window passed


class ApprovalDecision(StrEnum):
    """Approval request decision."""

    PENDING = auto()
    APPROVED = auto()
    DENIED = auto()


# ============================================================================
# File Enums
# ============================================================================


class FileType(StrEnum):
    """Types of stored files."""

    ID_PHOTO_FRONT = auto()
    ID_PHOTO_BACK = auto()
    SUPPORTING_DOCUMENT = auto()


class FileStatus(StrEnum):
    """File lifecycle status."""

    PENDING_UPLOAD = auto()  # Presign generated, awaiting upload
    UPLOADED = auto()  # Upload confirmed
    ATTACHED = auto()  # Linked to a visitor/visit
    MARKED_FOR_DELETION = auto()  # Retention expired
    DELETED = auto()  # Removed from storage


# ============================================================================
# Audit Enums
# ============================================================================


class AuditEventType(StrEnum):
    """Types of audit events."""

    # Auth events
    USER_LOGIN = auto()
    USER_LOGOUT = auto()
    TOKEN_REFRESH = auto()
    DEVICE_ENROLLED = auto()
    DEVICE_REVOKED = auto()
    LOGIN_FAILED = auto()

    # Visit events
    VISIT_CREATED = auto()
    VISIT_UPDATED = auto()
    VISIT_CANCELLED = auto()
    VISITOR_ARRIVED = auto()
    ENTRY_GRANTED = auto()
    ENTRY_DENIED = auto()

    # Approval events
    APPROVAL_REQUESTED = auto()
    APPROVAL_DECIDED = auto()
    APPROVED_WITHOUT_CC = auto()  # Critical audit event

    # CC events
    CC_STATUS_CHANGED = auto()

    # Lookup events
    ID_LOOKUP_PERFORMED = auto()
    WORKER_PROFILE_VIEWED = auto()

    # File events
    FILE_UPLOADED = auto()
    FILE_ATTACHED = auto()
    FILE_DOWNLOADED = auto()
    FILE_DELETED = auto()

    # Admin events
    USER_CREATED = auto()
    USER_UPDATED = auto()
    USER_DEACTIVATED = auto()
    SITE_CONFIGURED = auto()
    BRANCH_CREATED = auto()


# ============================================================================
# Real-time Event Enums
# ============================================================================


class RealtimeEventType(StrEnum):
    """WebSocket event types for real-time updates."""

    # Visit events
    VISIT_CREATED = auto()
    VISIT_UPDATED = auto()
    VISIT_ARRIVED = auto()
    ENTRY_GRANTED = auto()
    ENTRY_DENIED = auto()
    VISIT_CANCELLED = auto()

    # Approval events
    APPROVAL_REQUESTED = auto()
    APPROVAL_DECIDED = auto()

    # CC events
    CC_STATUS_CHANGED = auto()

    # System events
    CONNECTION_ESTABLISHED = auto()
    HEARTBEAT = auto()
    REPLAY_COMPLETE = auto()
