"""
FastAPI application instance creation.
"""

from fastapi import FastAPI
from fastapi.responses import ORJSONResponse

from server.config import get_settings


def create_app_instance() -> FastAPI:
    """Create the FastAPI application instance."""
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Secure visitor management system for government/high-security facilities",
        # Use ORJSONResponse for faster JSON serialization
        default_response_class=ORJSONResponse,
        # Disable docs in production
        docs_url="/docs" if settings.environment != "production" else None,
        redoc_url="/redoc" if settings.environment != "production" else None,
        openapi_url="/openapi.json" if settings.environment != "production" else None,
    )

    return app


# Create the app instance
app = create_app_instance()
