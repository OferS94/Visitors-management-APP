"""
Database models package.
Import all models here to ensure they're registered with SQLAlchemy.
"""

from app.infrastructure.db.models.approval_request import ApprovalRequest
from app.infrastructure.db.models.audit_event import AuditEvent
from app.infrastructure.db.models.event_outbox import EventOutbox
from app.infrastructure.db.models.file_object import FileObject
from app.infrastructure.db.models.site import Branch, Site
from app.infrastructure.db.models.user import RefreshToken, User, UserDevice
from app.infrastructure.db.models.visit import Visit, VisitGroup
from app.infrastructure.db.models.visitor_identity import ServicePermission, VisitorIdentity
from app.infrastructure.db.models.worker_profile import WorkerProfile

__all__ = [
    "User",
    "UserDevice",
    "RefreshToken",
    "Site",
    "Branch",
    "VisitorIdentity",
    "ServicePermission",
    "Visit",
    "VisitGroup",
    "ApprovalRequest",
    "WorkerProfile",
    "AuditEvent",
    "EventOutbox",
    "FileObject",
]
