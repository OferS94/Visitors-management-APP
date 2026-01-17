"""
ApprovalRequest ORM model.
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.common.enums import ApprovalDecision, CCStatus
from app.infrastructure.db.base import Base, TimestampMixin


class ApprovalRequest(Base, TimestampMixin):
    """
    Approval request for a visit.
    Captures the decision and any acknowledgment of missing CC approval.
    """

    __tablename__ = "approval_requests"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    visit_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("visits.id", ondelete="CASCADE"), index=True
    )

    # Approver info
    approver_user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id"), index=True
    )
    is_primary_approver: Mapped[bool] = mapped_column(Boolean, default=True)

    # Decision
    decision: Mapped[ApprovalDecision] = mapped_column(
        Enum(ApprovalDecision), default=ApprovalDecision.PENDING, index=True
    )
    decided_at: Mapped[datetime | None] = mapped_column(DateTime)

    # CC status at time of decision (snapshot for audit)
    cc_status_at_decision: Mapped[CCStatus | None] = mapped_column(Enum(CCStatus))

    # Critical: Acknowledgment of approving without CC
    approved_without_cc: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    cc_missing_acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime)
    cc_missing_acknowledgment_text: Mapped[str | None] = mapped_column(Text)

    # Reason (especially for denials)
    decision_reason: Mapped[str | None] = mapped_column(String(500))
    notes: Mapped[str | None] = mapped_column(Text)

    # Request metadata
    requested_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime)  # Escalation timeout

    # Notification tracking
    notification_sent_at: Mapped[datetime | None] = mapped_column(DateTime)
    reminder_sent_at: Mapped[datetime | None] = mapped_column(DateTime)

    # Relationships
    visit = relationship("Visit", back_populates="approval_requests")
    approver = relationship("User")

    @property
    def is_pending(self) -> bool:
        """Check if still awaiting decision."""
        return self.decision == ApprovalDecision.PENDING

    @property
    def is_expired(self) -> bool:
        """Check if request has expired."""
        if self.expires_at is None:
            return False
        return datetime.utcnow() > self.expires_at and self.is_pending
