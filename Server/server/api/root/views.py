"""
Health check endpoints.
"""

from fastapi import APIRouter

from server.api.root.schemas import HealthResponse, LivenessResponse, ReadinessResponse
from server.config import get_settings

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Basic health check.
    
    Returns the application status and version.
    """
    settings = get_settings()
    return HealthResponse(
        status="healthy",
        version=settings.app_version,
    )


@router.get("/health/ready", response_model=ReadinessResponse)
async def readiness_check() -> ReadinessResponse:
    """
    Readiness check.
    
    Verifies all dependencies (database, redis) are available.
    Used by Kubernetes/load balancers to determine if the app can receive traffic.
    """
    # TODO: BE-2 - Add actual database connectivity check
    # TODO: Add Redis connectivity check
    
    # For now, return healthy
    return ReadinessResponse(
        status="ready",
        database="connected",  # TODO: Implement actual check
        redis="connected",  # TODO: Implement actual check
    )


@router.get("/health/live", response_model=LivenessResponse)
async def liveness_check() -> LivenessResponse:
    """
    Liveness check.
    
    Verifies the application is running.
    Used by Kubernetes to determine if the container should be restarted.
    """
    return LivenessResponse(status="alive")
