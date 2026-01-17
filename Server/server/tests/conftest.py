"""
Pytest configuration and shared fixtures.
"""

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient

from server.config import Settings
from server.main import create_app


@pytest.fixture
def settings() -> Settings:
    """Test settings with overrides."""
    return Settings(
        environment="development",
        debug=True,
        postgres_host="localhost",
        postgres_db="visitor_management_test",
        jwt_secret_key="test-secret-key-not-for-production",
        field_encryption_key="dGVzdC1lbmNyeXB0aW9uLWtleS0zMmJ5dGVz",
        hmac_secret_key="test-hmac-key-not-for-production-use-32chars",
    )


@pytest.fixture
def app():
    """Create test application."""
    return create_app()


@pytest.fixture
def client(app) -> TestClient:
    """Synchronous test client."""
    return TestClient(app)


@pytest.fixture
async def async_client(app) -> AsyncClient:
    """Asynchronous test client."""
    async with AsyncClient(app=app, base_url="http://test") as client:
        yield client
