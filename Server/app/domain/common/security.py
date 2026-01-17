"""
Security helpers for masking and field-level access control.
"""

from typing import Any, TypeVar

from pydantic import BaseModel

from app.domain.common.enums import UserRole

T = TypeVar("T", bound=BaseModel)


# ============================================================================
# Field Masking
# ============================================================================


def mask_id_number(id_number: str) -> str:
    """Mask an ID number, showing only last 4 digits."""
    if len(id_number) <= 4:
        return "****"
    return f"****{id_number[-4:]}"


def mask_phone(phone: str) -> str:
    """Mask a phone number, showing only last 4 digits."""
    digits_only = "".join(c for c in phone if c.isdigit())
    if len(digits_only) <= 4:
        return "****"
    return f"****{digits_only[-4:]}"


def mask_email(email: str) -> str:
    """Mask an email address."""
    if "@" not in email:
        return "****"
    local, domain = email.rsplit("@", 1)
    if len(local) <= 2:
        return f"**@{domain}"
    return f"{local[0]}***{local[-1]}@{domain}"


# ============================================================================
# Field-Level Access Control
# ============================================================================


class FieldAccessPolicy:
    """Defines which roles can see which fields."""

    # Full access to all fields
    FULL_ACCESS_ROLES = {UserRole.SUPER_ADMIN, UserRole.SITE_ADMIN}

    # Roles that can see unmasked ID numbers
    ID_NUMBER_VISIBLE_ROLES = {
        UserRole.SUPER_ADMIN,
        UserRole.SITE_ADMIN,
        UserRole.SECURITY_GUARD,  # SG needs for verification
    }

    # Roles that can see visitor contact info
    CONTACT_VISIBLE_ROLES = {
        UserRole.SUPER_ADMIN,
        UserRole.SITE_ADMIN,
        UserRole.APPROVER,
        UserRole.REQUESTER,
    }

    @classmethod
    def can_see_full_id(cls, role: UserRole) -> bool:
        """Check if role can see unmasked ID numbers."""
        return role in cls.ID_NUMBER_VISIBLE_ROLES

    @classmethod
    def can_see_contact_info(cls, role: UserRole) -> bool:
        """Check if role can see contact information."""
        return role in cls.CONTACT_VISIBLE_ROLES

    @classmethod
    def has_full_access(cls, role: UserRole) -> bool:
        """Check if role has full field access."""
        return role in cls.FULL_ACCESS_ROLES


def apply_field_mask(
    data: dict[str, Any],
    role: UserRole,
    id_fields: set[str] | None = None,
    contact_fields: set[str] | None = None,
) -> dict[str, Any]:
    """
    Apply field masking based on user role.

    Args:
        data: Dictionary of field values
        role: User's role
        id_fields: Fields containing ID numbers to mask
        contact_fields: Fields containing contact info to mask

    Returns:
        Dictionary with appropriate fields masked
    """
    result = data.copy()
    id_fields = id_fields or {"id_number", "id_number_decrypted"}
    contact_fields = contact_fields or {"phone", "email"}

    # Mask ID fields if role doesn't have access
    if not FieldAccessPolicy.can_see_full_id(role):
        for field in id_fields:
            if field in result and result[field]:
                result[field] = mask_id_number(str(result[field]))

    # Mask contact fields if role doesn't have access
    if not FieldAccessPolicy.can_see_contact_info(role):
        for field in contact_fields:
            if field in result and result[field]:
                value = str(result[field])
                if "@" in value:
                    result[field] = mask_email(value)
                else:
                    result[field] = mask_phone(value)

    return result


# ============================================================================
# Sensitive Data Redaction for Logs
# ============================================================================


SENSITIVE_FIELD_PATTERNS = {
    "password",
    "token",
    "secret",
    "key",
    "auth",
    "credential",
    "id_number",
    "ssn",
    "credit_card",
}


def redact_sensitive_data(data: dict[str, Any], depth: int = 0, max_depth: int = 5) -> dict[str, Any]:
    """
    Redact sensitive fields from a dictionary for safe logging.

    Args:
        data: Dictionary to redact
        depth: Current recursion depth
        max_depth: Maximum recursion depth

    Returns:
        Dictionary with sensitive values redacted
    """
    if depth >= max_depth:
        return {"_truncated": True}

    result = {}
    for key, value in data.items():
        key_lower = key.lower()

        # Check if this is a sensitive field
        is_sensitive = any(pattern in key_lower for pattern in SENSITIVE_FIELD_PATTERNS)

        if is_sensitive:
            result[key] = "[REDACTED]"
        elif isinstance(value, dict):
            result[key] = redact_sensitive_data(value, depth + 1, max_depth)
        elif isinstance(value, list):
            result[key] = [
                redact_sensitive_data(item, depth + 1, max_depth)
                if isinstance(item, dict)
                else item
                for item in value
            ]
        else:
            result[key] = value

    return result
