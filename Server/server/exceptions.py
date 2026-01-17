"""
Base exception classes for the application.
All custom exceptions inherit from these base classes.
"""

from typing import Any


class BaseAppException(Exception):
    """Base exception for all application errors."""

    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"
    message: str = "An internal error occurred"

    def __init__(
        self,
        message: str | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.message = message or self.message
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> dict[str, Any]:
        """Convert exception to dictionary for API response."""
        return {
            "error": {
                "code": self.error_code,
                "message": self.message,
                "details": self.details,
            }
        }


# =============================================================================
# Authentication & Authorization Errors
# =============================================================================


class AuthenticationError(BaseAppException):
    """Failed to authenticate user."""

    status_code = 401
    error_code = "AUTHENTICATION_FAILED"
    message = "Authentication failed"


class InvalidCredentialsError(AuthenticationError):
    """Invalid username or password."""

    error_code = "INVALID_CREDENTIALS"
    message = "Invalid username or password"


class TokenExpiredError(AuthenticationError):
    """JWT token has expired."""

    error_code = "TOKEN_EXPIRED"
    message = "Token has expired"


class InvalidTokenError(AuthenticationError):
    """JWT token is invalid."""

    error_code = "INVALID_TOKEN"
    message = "Invalid token"


class DeviceNotBoundError(AuthenticationError):
    """Device is not bound to user account."""

    error_code = "DEVICE_NOT_BOUND"
    message = "Device is not registered for this user"


class AuthorizationError(BaseAppException):
    """User lacks permission for this action."""

    status_code = 403
    error_code = "ACCESS_DENIED"
    message = "Access denied"


class InsufficientRoleError(AuthorizationError):
    """User's role does not permit this action."""

    error_code = "INSUFFICIENT_ROLE"
    message = "Insufficient permissions for this action"


class SiteAccessDeniedError(AuthorizationError):
    """User does not have access to this site."""

    error_code = "SITE_ACCESS_DENIED"
    message = "You do not have access to this site"


# =============================================================================
# Resource Errors
# =============================================================================


class NotFoundError(BaseAppException):
    """Resource not found."""

    status_code = 404
    error_code = "NOT_FOUND"
    message = "Resource not found"

    def __init__(
        self,
        resource_type: str,
        resource_id: str | None = None,
        message: str | None = None,
    ) -> None:
        if message is None:
            message = f"{resource_type} not found"
            if resource_id:
                message = f"{resource_type} with id '{resource_id}' not found"
        super().__init__(
            message=message,
            details={"resource_type": resource_type, "resource_id": resource_id},
        )


class ConflictError(BaseAppException):
    """Resource conflict (duplicate, concurrent modification, etc.)."""

    status_code = 409
    error_code = "CONFLICT"
    message = "Resource conflict"


class DuplicateError(ConflictError):
    """Duplicate resource."""

    error_code = "DUPLICATE"
    message = "Resource already exists"


# =============================================================================
# Validation Errors
# =============================================================================


class ValidationError(BaseAppException):
    """Validation failed."""

    status_code = 422
    error_code = "VALIDATION_ERROR"
    message = "Validation failed"

    def __init__(
        self,
        message: str,
        field: str | None = None,
        **kwargs: Any,
    ) -> None:
        details = kwargs
        if field:
            details["field"] = field
        super().__init__(message=message, details=details)


class BusinessRuleError(BaseAppException):
    """Business rule violation."""

    status_code = 422
    error_code = "BUSINESS_RULE_VIOLATION"
    message = "Business rule violated"

    def __init__(self, rule: str, message: str | None = None) -> None:
        super().__init__(
            message=message or f"Business rule violated: {rule}",
            details={"rule": rule},
        )


class InvalidStateTransitionError(BusinessRuleError):
    """Invalid state transition attempted."""

    error_code = "INVALID_STATE_TRANSITION"

    def __init__(
        self,
        entity_type: str,
        current_state: str,
        target_state: str,
        reason: str | None = None,
    ) -> None:
        message = f"Cannot transition {entity_type} from '{current_state}' to '{target_state}'"
        if reason:
            message += f": {reason}"
        super().__init__(
            rule="state_transition",
            message=message,
        )
        self.details.update({
            "entity_type": entity_type,
            "current_state": current_state,
            "target_state": target_state,
        })


# =============================================================================
# External Service Errors
# =============================================================================


class ExternalServiceError(BaseAppException):
    """Error communicating with external service."""

    status_code = 502
    error_code = "EXTERNAL_SERVICE_ERROR"
    message = "External service error"

    def __init__(self, service: str, message: str | None = None) -> None:
        super().__init__(
            message=message or f"Error communicating with {service}",
            details={"service": service},
        )


class DatabaseError(ExternalServiceError):
    """Database operation failed."""

    error_code = "DATABASE_ERROR"

    def __init__(self, message: str | None = None) -> None:
        super().__init__(service="database", message=message)


class StorageError(ExternalServiceError):
    """S3/Storage operation failed."""

    error_code = "STORAGE_ERROR"

    def __init__(self, message: str | None = None) -> None:
        super().__init__(service="storage", message=message)


# =============================================================================
# Rate Limiting
# =============================================================================


class RateLimitExceededError(BaseAppException):
    """Rate limit exceeded."""

    status_code = 429
    error_code = "RATE_LIMIT_EXCEEDED"
    message = "Rate limit exceeded"

    def __init__(self, retry_after: int | None = None) -> None:
        details = {}
        if retry_after:
            details["retry_after_seconds"] = retry_after
        super().__init__(details=details)
