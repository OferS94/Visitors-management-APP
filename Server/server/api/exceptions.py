"""
API-level exceptions.
These are specific to the HTTP/API layer.
"""

from server.exceptions import BaseAppException


class BadRequestError(BaseAppException):
    """Bad request - malformed or invalid request."""

    status_code = 400
    error_code = "BAD_REQUEST"
    message = "Bad request"


class PayloadTooLargeError(BaseAppException):
    """Payload too large."""

    status_code = 413
    error_code = "PAYLOAD_TOO_LARGE"
    message = "Request payload is too large"


class UnsupportedMediaTypeError(BaseAppException):
    """Unsupported media type."""

    status_code = 415
    error_code = "UNSUPPORTED_MEDIA_TYPE"
    message = "Unsupported media type"


class UnprocessableEntityError(BaseAppException):
    """Unprocessable entity - validation failed."""

    status_code = 422
    error_code = "UNPROCESSABLE_ENTITY"
    message = "Validation failed"
