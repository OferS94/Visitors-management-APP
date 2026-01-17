"""
Health check response schemas.
"""

from server.api.schemas import BaseSchema


class HealthResponse(BaseSchema):
    """Basic health check response."""

    status: str
    version: str


class ReadinessResponse(BaseSchema):
    """Readiness check response with dependency status."""

    status: str
    database: str
    redis: str


class LivenessResponse(BaseSchema):
    """Liveness check response."""

    status: str
