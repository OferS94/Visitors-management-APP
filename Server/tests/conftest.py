"""
Pytest configuration and shared fixtures.
"""

import pytest


@pytest.fixture
def anyio_backend():
    """Use asyncio for async tests."""
    return "asyncio"


# =============================================================================
# Placeholder fixtures - will be expanded in QA tickets
# =============================================================================


@pytest.fixture
def test_settings():
    """
    Override settings for testing.
    TODO: Expand in QA-1
    """
    from app.settings import Settings

    return Settings(
        environment="development",
        debug=True,
        postgres_host="localhost",
        postgres_db="visitor_management_test",
        jwt_secret_key="test-secret-key-not-for-production",
        field_encryption_key="dGVzdC1lbmNyeXB0aW9uLWtleS0zMi1ieXRlcw==",
        hmac_secret_key="test-hmac-key-not-for-production-use",
    )
