"""
Visit and VisitGroup ORM models.
"""

from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.domain.common.enums import CCStatus, VisitStatus
from app.infrastructure.db.base import Base, TimestampMixin


class VisitGroup(Base, TimestampMixin):
    """
    Groups multiple visits that share the same:
    - Arrival window
    - Branch
    - Approver
    """

    __tablename__ = "visit_groups"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)
    site_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("sites.id", ondelete="CASCADE"), index=True
    )
    branch_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("branches.id", ondelete="CASCADE"), index=True
    )

    # Shared arrival window
    arrival_window_start: Mapped[datetime] = mapped_column(DateTime, index=True)
    arrival_window_end: Mapped[datetime] = mapped_column(DateTime)

    # Shared purpose
    purpose: Mapped[str] = mapped_column(String(500))

    # Requester and approvers
    requester_user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id"), index=True
    )
    primary_approver_user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id")
    )
    backup_approver_user_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id")
    )

    # Group-level notes
    notes: Mapped[str | None] = mapped_column(Text)

    # Relationships
    visits = relationship("Visit", back_populates="visit_group")


class Visit(Base, TimestampMixin):
    """
    A single visit record representing one visitor's entry request.
    """

    __tablename__ = "visits"

    id: Mapped[UUID] = mapped_column(PGUUID(as_uuid=True), primary_key=True, default=uuid4)

    # Site and branch scoping
    site_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("sites.id", ondelete="CASCADE"), index=True
    )
    branch_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("branches.id", ondelete="CASCADE"), index=True
    )

    # Visitor reference
    visitor_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("visitor_identities.id"), index=True
    )

    # Optional group reference
    visit_group_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("visit_groups.id", ondelete="SET NULL"), index=True
    )

    # Arrival window
    arrival_window_start: Mapped[datetime] = mapped_column(DateTime, index=True)
    arrival_window_end: Mapped[datetime] = mapped_column(DateTime)

    # Visit details
    purpose: Mapped[str] = mapped_column(String(500))
    host_name: Mapped[str | None] = mapped_column(String(255))  # Person being visited
    notes: Mapped[str | None] = mapped_column(Text)

    # Security flags
    is_armed: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    vehicle_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    vehicle_plate_number: Mapped[str | None] = mapped_column(String(20))

    # Requester and approvers
    requester_user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id"), index=True
    )
    primary_approver_user_id: Mapped[UUID] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id"), index=True
    )
    backup_approver_user_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id")
    )

    # Visit status
    status: Mapped[VisitStatus] = mapped_column(
        Enum(VisitStatus), default=VisitStatus.SCHEDULED, index=True
    )

    # CC status (informational only)
    cc_status: Mapped[CCStatus] = mapped_column(
        Enum(CCStatus), default=CCStatus.PENDING, index=True
    )
    cc_reviewed_at: Mapped[datetime | None] = mapped_column(DateTime)
    cc_reviewer_user_id: Mapped[UUID | None] = mapped_column(PGUUID(as_uuid=True))

    # Lifecycle timestamps
    arrived_at: Mapped[datetime | None] = mapped_column(DateTime)
    entry_granted_at: Mapped[datetime | None] = mapped_column(DateTime)
    entry_granted_by_user_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id")
    )
    denied_at: Mapped[datetime | None] = mapped_column(DateTime)
    denied_by_user_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id")
    )
    denied_reason: Mapped[str | None] = mapped_column(String(500))
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime)
    cancelled_by_user_id: Mapped[UUID | None] = mapped_column(
        PGUUID(as_uuid=True), ForeignKey("users.id")
    )
    cancelled_reason: Mapped[str | None] = mapped_column(String(500))

    # Relationships
    site = relationship("Site", back_populates="visits")
    branch = relationship("Branch", back_populates="visits")
    visitor = relationship("VisitorIdentity", back_populates="visits")
    visit_group = relationship("VisitGroup", back_populates="visits")
    approval_requests = relationship("ApprovalRequest", back_populates="visit")

    # Relationship shortcuts
    requester = relationship("User", foreign_keys=[requester_user_id])
    primary_approver = relationship("User", foreign_keys=[primary_approver_user_id])
    backup_approver = relationship("User", foreign_keys=[backup_approver_user_id])
    entry_granted_by = relationship("User", foreign_keys=[entry_granted_by_user_id])

    @property
    def is_in_arrival_window(self) -> bool:
        """Check if current time is within arrival window."""
        now = datetime.utcnow()
        return self.arrival_window_start <= now <= self.arrival_window_end

    @property
    def is_arrival_window_expired(self) -> bool:
        """Check if arrival window has passed."""
        return datetime.utcnow() > self.arrival_window_end

    @property
    def can_check_in(self) -> bool:
        """Check if visitor can be checked in."""
        return self.status == VisitStatus.SCHEDULED and self.is_in_arrival_window

    @property
    def can_grant_entry(self) -> bool:
        """Check if entry can be granted."""
        return self.status == VisitStatus.ARRIVED
