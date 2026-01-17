"""
EventOutbox ORM model for reliable event publishing (transactional outbox pattern).
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, Index, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column

from app.domain.common.enums import RealtimeEventType
from app.infrastructure.db.base import Base


class EventOutbox(Base):
    """
    Transactional outbox for reliable event publishing.
    Events are written to this table in the same transaction as the business data,
    then published to WebSocket clients by a background dispatcher.
    """

    __tablename__ = "event_outbox"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)

    # Event info
    event_type: Mapped[str] = mapped_column(String(50), index=True)
    event_version: Mapped[int] = mapped_column(Integer, default=1)

    # Payload
    payload: Mapped[dict] = mapped_column(JSONB)

    # Routing - which channels should receive this event
    site_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)
    target_user_ids: Mapped[list | None] = mapped_column(JSONB)  # Specific user channels
    target_channels: Mapped[list | None] = mapped_column(JSONB)  # e.g., ["site:123:sg"]

    # Processing status
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime)
    is_processed: Mapped[bool] = mapped_column(Boolean, default=False, index=True)

    # Retry handling
    attempt_count: Mapped[int] = mapped_column(Integer, default=0)
    last_attempt_at: Mapped[datetime | None] = mapped_column(DateTime)
    last_error: Mapped[str | None] = mapped_column(String(500))

    # Ordering - monotonic sequence for replay
    sequence_number: Mapped[int] = mapped_column(Integer, autoincrement=True, unique=True)

    # Composite indexes
    __table_args__ = (
        Index("ix_event_outbox_unprocessed", "is_processed", "created_at"),
        Index("ix_event_outbox_site_sequence", "site_id", "sequence_number"),
    )

    def mark_processed(self) -> None:
        """Mark event as successfully processed."""
        self.is_processed = True
        self.processed_at = datetime.utcnow()

    def record_attempt(self, error: str | None = None) -> None:
        """Record a processing attempt."""
        self.attempt_count += 1
        self.last_attempt_at = datetime.utcnow()
        if error:
            self.last_error = error[:500]  # Truncate if needed
