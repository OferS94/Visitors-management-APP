"""
AuditEvent ORM model - append-only audit log.
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, Enum, Index, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.common.enums import AuditEventType
from app.infrastructure.db.base import Base


class AuditEvent(Base):
    """
    Append-only audit event log.
    This table should never have UPDATE or DELETE operations.
    """

    __tablename__ = "audit_events"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)

    # Timestamp - critical for ordering
    timestamp: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, index=True
    )

    # Event type
    event_type: Mapped[AuditEventType] = mapped_column(Enum(AuditEventType), index=True)

    # Actor (who performed the action)
    actor_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)
    actor_role: Mapped[str | None] = mapped_column(String(50))
    actor_ip: Mapped[str | None] = mapped_column(String(45))  # IPv6 max
    actor_device_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))

    # Site scoping
    site_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)

    # Resource being acted upon
    resource_type: Mapped[str | None] = mapped_column(String(50), index=True)
    resource_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)

    # Related entities (for cross-reference)
    visit_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)
    visitor_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)
    approval_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)

    # Event details
    description: Mapped[str | None] = mapped_column(Text)
    metadata: Mapped[dict | None] = mapped_column(JSONB)

    # Correlation ID for tracing related events
    correlation_id: Mapped[str | None] = mapped_column(String(64), index=True)

    # Composite indexes for common queries
    __table_args__ = (
        Index("ix_audit_events_site_timestamp", "site_id", "timestamp"),
        Index("ix_audit_events_actor_timestamp", "actor_id", "timestamp"),
        Index("ix_audit_events_type_timestamp", "event_type", "timestamp"),
        Index("ix_audit_events_visit_timestamp", "visit_id", "timestamp"),
    )
