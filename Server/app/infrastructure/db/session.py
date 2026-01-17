"""
Database session management.
"""

from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.base import get_default_session_factory


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency for getting database sessions.
    Use with FastAPI's Depends().
    """
    session_factory = get_default_session_factory()
    async with session_factory() as session:
        try:
            yield session
        finally:
            await session.close()


@asynccontextmanager
async def get_session_context() -> AsyncGenerator[AsyncSession, None]:
    """
    Context manager for getting database sessions.
    Use when not in a FastAPI route context.
    """
    session_factory = get_default_session_factory()
    async with session_factory() as session:
        try:
            yield session
        finally:
            await session.close()
