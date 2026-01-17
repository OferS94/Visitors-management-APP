"""
Domain error hierarchy.
All domain-specific exceptions inherit from DomainError.
"""

from typing import Any


class DomainError(Exception):
    """Base class for all domain errors."""

    error_code: str = "DOMAIN_ERROR"
    status_code: int = 400

    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details or {}


class NotFoundError(DomainError):
    """Resource not found."""

    error_code = "NOT_FOUND"
    status_code = 404

    def __init__(
        self, resource_type: str, resource_id: str | None = None, message: str | None = None
    ) -> None:
        msg = message or f"{resource_type} not found"
        if resource_id:
            msg = f"{resource_type} with id '{resource_id}' not found"
        super().__init__(msg, {"resource_type": resource_type, "resource_id": resource_id})


class AuthenticationError(DomainError):
    """Authentication failed."""

    error_code = "AUTHENTICATION_FAILED"
    status_code = 401

    def __init__(self, message: str = "Authentication failed") -> None:
        super().__init__(message)


class AuthorizationError(DomainError):
    """User lacks permission for this action."""

    error_code = "ACCESS_DENIED"
    status_code = 403

    def __init__(
        self,
        message: str = "Access denied",
        required_permission: str | None = None,
        resource_type: str | None = None,
    ) -> None:
        details = {}
        if required_permission:
            details["required_permission"] = required_permission
        if resource_type:
            details["resource_type"] = resource_type
        super().__init__(message, details)


class ValidationError(DomainError):
    """Domain validation failed."""

    error_code = "VALIDATION_ERROR"
    status_code = 422

    def __init__(self, message: str, field: str | None = None, **kwargs: Any) -> None:
        details = kwargs
        if field:
            details["field"] = field
        super().__init__(message, details)


class ConflictError(DomainError):
    """Resource conflict (e.g., duplicate, concurrent modification)."""

    error_code = "CONFLICT"
    status_code = 409

    def __init__(self, message: str, **kwargs: Any) -> None:
        super().__init__(message, kwargs)


class BusinessRuleViolation(DomainError):
    """A business rule was violated."""

    error_code = "BUSINESS_RULE_VIOLATION"
    status_code = 422

    def __init__(self, rule: str, message: str | None = None) -> None:
        msg = message or f"Business rule violated: {rule}"
        super().__init__(msg, {"rule": rule})


class InvalidStateTransition(DomainError):
    """Invalid state transition attempted."""

    error_code = "INVALID_STATE_TRANSITION"
    status_code = 422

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
            message,
            {
                "entity_type": entity_type,
                "current_state": current_state,
                "target_state": target_state,
            },
        )


class ExternalServiceError(DomainError):
    """Error communicating with external service."""

    error_code = "EXTERNAL_SERVICE_ERROR"
    status_code = 502

    def __init__(self, service: str, message: str | None = None) -> None:
        msg = message or f"Error communicating with {service}"
        super().__init__(msg, {"service": service})


class RateLimitExceeded(DomainError):
    """Rate limit exceeded."""

    error_code = "RATE_LIMIT_EXCEEDED"
    status_code = 429

    def __init__(self, message: str = "Rate limit exceeded", retry_after: int | None = None) -> None:
        details = {}
        if retry_after:
            details["retry_after_seconds"] = retry_after
        super().__init__(message, details)
