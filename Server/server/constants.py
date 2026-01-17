"""
Shared constants used across the application.
"""

from fastapi.security import HTTPBearer

# =============================================================================
# Security
# =============================================================================

# Bearer token security scheme for OpenAPI docs
SECURITY_BEARER = HTTPBearer(
    scheme_name="JWT",
    description="Enter your JWT access token",
    auto_error=True,
)

# =============================================================================
# API
# =============================================================================

API_V1_PREFIX = "/api/v1"

# =============================================================================
# Pagination
# =============================================================================

DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# =============================================================================
# Date/Time Formats
# =============================================================================

DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
DATE_FORMAT = "%Y-%m-%d"
TIME_FORMAT = "%H:%M:%S"

# =============================================================================
# Headers
# =============================================================================

HEADER_REQUEST_ID = "X-Request-ID"
HEADER_CORRELATION_ID = "X-Correlation-ID"

# =============================================================================
# WebSocket
# =============================================================================

WS_CHANNEL_SITE_SG = "site:{site_id}:sg"  # Security guard channel per site
WS_CHANNEL_USER = "user:{user_id}"  # Personal user channel

# =============================================================================
# File Upload
# =============================================================================

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
ALLOWED_DOCUMENT_EXTENSIONS = {".pdf"}

# =============================================================================
# Audit Event Categories
# =============================================================================

AUDIT_CATEGORY_AUTH = "AUTH"
AUDIT_CATEGORY_VISIT = "VISIT"
AUDIT_CATEGORY_APPROVAL = "APPROVAL"
AUDIT_CATEGORY_LOOKUP = "LOOKUP"
AUDIT_CATEGORY_FILE = "FILE"
AUDIT_CATEGORY_ADMIN = "ADMIN"
