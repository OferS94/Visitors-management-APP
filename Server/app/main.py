"""
Main FastAPI application entry point.
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse

from app.logging_config import LoggerContextMiddleware, get_logger, setup_logging
from app.settings import get_settings

# Setup logging before anything else
setup_logging()

logger = get_logger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler for startup/shutdown."""
    logger.info(
        "application_starting",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.environment,
    )

    # Startup: Initialize connections
    # Database pool will be created lazily on first request
    # S3 client will be created lazily

    yield

    # Shutdown: Cleanup
    logger.info("application_shutting_down")
    # Close database connections, etc.


def create_application() -> FastAPI:
    """Application factory."""
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Secure visitor management system for government/high-security facilities",
        docs_url="/docs" if settings.environment != "production" else None,
        redoc_url="/redoc" if settings.environment != "production" else None,
        openapi_url="/openapi.json" if settings.environment != "production" else None,
        default_response_class=ORJSONResponse,
        lifespan=lifespan,
    )

    # Add middlewares
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(LoggerContextMiddleware)

    # Include API routers
    from app.api.router import api_router

    app.include_router(api_router, prefix="/api/v1")

    # Register exception handlers
    from app.api.error_handlers import register_exception_handlers

    register_exception_handlers(app)

    return app


# Create app instance
app = create_application()


# Health check endpoints (outside /api/v1 for load balancer compatibility)
@app.get("/health", tags=["Health"])
async def health_check() -> dict[str, str]:
    """Basic health check endpoint."""
    return {"status": "healthy", "version": settings.app_version}


@app.get("/health/ready", tags=["Health"])
async def readiness_check() -> dict[str, str]:
    """
    Readiness check - verifies all dependencies are available.
    Used by Kubernetes/load balancers to determine if app can receive traffic.
    """
    # TODO: Add actual dependency checks (DB, Redis, S3)
    # For now, return healthy
    return {"status": "ready"}


@app.get("/health/live", tags=["Health"])
async def liveness_check() -> dict[str, str]:
    """
    Liveness check - verifies the application is running.
    Used by Kubernetes to determine if container should be restarted.
    """
    return {"status": "alive"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.environment == "development",
        log_level=settings.log_level.lower(),
    )
