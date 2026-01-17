"""
SQLAlchemy base configuration and engine setup.
"""

from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import MetaData, func
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.settings import get_settings

# Naming convention for constraints (helps with migrations)
convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(AsyncAttrs, DeclarativeBase):
    """Base class for all ORM models."""

    metadata = MetaData(naming_convention=convention)

    # Type annotation map for custom types
    type_annotation_map = {
        UUID: mapped_column(type_=None),  # Will use proper UUID type
    }


class TimestampMixin:
    """Mixin for created_at and updated_at timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        default=func.now(),
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        default=func.now(),
        server_default=func.now(),
        onupdate=func.now(),
    )


class SoftDeleteMixin:
    """Mixin for soft delete functionality."""

    deleted_at: Mapped[datetime | None] = mapped_column(default=None)
    is_deleted: Mapped[bool] = mapped_column(default=False)

    def soft_delete(self) -> None:
        """Mark record as deleted."""
        self.deleted_at = datetime.utcnow()
        self.is_deleted = True


def get_engine(settings: Any | None = None):
    """Create async engine instance."""
    settings = settings or get_settings()

    return create_async_engine(
        settings.database_url,
        echo=settings.debug,
        pool_size=settings.postgres_pool_size,
        max_overflow=settings.postgres_max_overflow,
        pool_pre_ping=True,  # Verify connections before use
    )


def get_session_factory(engine: Any | None = None):
    """Create session factory."""
    engine = engine or get_engine()

    return async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
        autoflush=False,
    )


# Default instances (lazy initialization)
_engine = None
_session_factory = None


def get_default_engine():
    """Get or create default engine."""
    global _engine
    if _engine is None:
        _engine = get_engine()
    return _engine


def get_default_session_factory():
    """Get or create default session factory."""
    global _session_factory
    if _session_factory is None:
        _session_factory = get_session_factory(get_default_engine())
    return _session_factory
