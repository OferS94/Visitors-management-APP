"""
API Dependencies - Dependency Injection and Guards.
Provides reusable dependencies for routes.
"""

from typing import Annotated

from fastapi import Depends, Header, Request

from app.settings import Settings, get_settings

# Type alias for injected settings
SettingsDep = Annotated[Settings, Depends(get_settings)]


async def get_client_ip(request: Request) -> str:
    """Extract client IP from request, handling proxies."""
    # Check X-Forwarded-For header (set by reverse proxies)
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        # Take the first IP in the chain (original client)
        return forwarded_for.split(",")[0].strip()

    # Check X-Real-IP header
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip

    # Fall back to direct connection IP
    if request.client:
        return request.client.host

    return "unknown"


ClientIPDep = Annotated[str, Depends(get_client_ip)]


# =============================================================================
# Placeholder dependencies - will be implemented in later tickets
# =============================================================================


async def get_current_user():
    """
    Get current authenticated user from JWT token.
    TODO: Implement in BE-10 (Login endpoint + JWT)
    """
    raise NotImplementedError("Implement in BE-10")


async def get_current_active_user():
    """
    Get current user and verify they are active.
    TODO: Implement in BE-10
    """
    raise NotImplementedError("Implement in BE-10")


async def require_role(*roles):
    """
    Dependency factory to require specific roles.
    TODO: Implement in BE-4 (RBAC primitives)
    """
    raise NotImplementedError("Implement in BE-4")


async def require_site_access(site_id: str):
    """
    Verify user has access to the specified site.
    TODO: Implement in BE-4 (Site scoping guard)
    """
    raise NotImplementedError("Implement in BE-4")


async def get_uow():
    """
    Get Unit of Work for transaction management.
    TODO: Implement in BE-3
    """
    raise NotImplementedError("Implement in BE-3")
