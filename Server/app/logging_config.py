"""
Structured logging configuration using structlog.
Provides JSON logging for production and pretty console output for development.
"""

import logging
import sys
from typing import Any

import structlog
from structlog.types import Processor

from app.settings import get_settings


def setup_logging() -> None:
    """Configure structured logging for the application."""
    settings = get_settings()

    # Determine processors based on environment
    shared_processors: list[Processor] = [
        structlog.contextvars.merge_contextvars,
        structlog.stdlib.add_log_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.UnicodeDecoder(),
    ]

    if settings.environment == "development":
        # Pretty console output for development
        processors: list[Processor] = [
            *shared_processors,
            structlog.dev.ConsoleRenderer(colors=True),
        ]
    else:
        # JSON output for production
        processors = [
            *shared_processors,
            structlog.processors.format_exc_info,
            structlog.processors.JSONRenderer(),
        ]

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # Configure standard library logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=getattr(logging, settings.log_level.upper()),
    )

    # Reduce noise from third-party libraries
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.engine").setLevel(
        logging.DEBUG if settings.debug else logging.WARNING
    )
    logging.getLogger("botocore").setLevel(logging.WARNING)
    logging.getLogger("boto3").setLevel(logging.WARNING)


def get_logger(name: str) -> structlog.stdlib.BoundLogger:
    """Get a logger instance with the given name."""
    return structlog.get_logger(name)


class LoggerContextMiddleware:
    """Middleware to add request context to all log messages."""

    def __init__(self, app: Any) -> None:
        self.app = app

    async def __call__(self, scope: dict[str, Any], receive: Any, send: Any) -> None:
        if scope["type"] not in ("http", "websocket"):
            await self.app(scope, receive, send)
            return

        # Clear any existing context
        structlog.contextvars.clear_contextvars()

        # Bind request-specific context
        request_id = scope.get("headers", {})
        structlog.contextvars.bind_contextvars(
            path=scope.get("path", ""),
            method=scope.get("method", ""),
        )

        await self.app(scope, receive, send)


# Convenience logger for audit events
class AuditLogger:
    """Specialized logger for security audit events."""

    def __init__(self) -> None:
        self._logger = get_logger("audit")

    def log_auth_attempt(
        self,
        *,
        user_id: str | None,
        success: bool,
        ip_address: str,
        device_id: str | None = None,
        reason: str | None = None,
    ) -> None:
        """Log authentication attempt."""
        self._logger.info(
            "auth_attempt",
            user_id=user_id,
            success=success,
            ip_address=ip_address,
            device_id=device_id,
            reason=reason,
            audit_type="AUTH",
        )

    def log_data_access(
        self,
        *,
        actor_id: str,
        resource_type: str,
        resource_id: str,
        action: str,
        site_id: str | None = None,
    ) -> None:
        """Log data access for compliance."""
        self._logger.info(
            "data_access",
            actor_id=actor_id,
            resource_type=resource_type,
            resource_id=resource_id,
            action=action,
            site_id=site_id,
            audit_type="ACCESS",
        )

    def log_sensitive_operation(
        self,
        *,
        actor_id: str,
        operation: str,
        details: dict[str, Any],
        site_id: str | None = None,
    ) -> None:
        """Log sensitive operations like approvals, deletions."""
        self._logger.warning(
            "sensitive_operation",
            actor_id=actor_id,
            operation=operation,
            details=details,
            site_id=site_id,
            audit_type="SENSITIVE",
        )


# Global audit logger instance
audit_logger = AuditLogger()
