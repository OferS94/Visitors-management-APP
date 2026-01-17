"""
Authentication routes.
"""

from fastapi import APIRouter, Depends, Request, status
from pydantic import BaseModel, Field

router = APIRouter()


class LoginRequest(BaseModel):
    """Login request payload."""

    username: str = Field(..., min_length=1, max_length=255)
    password: str = Field(..., min_length=1)
    device_id: str | None = Field(None, description="Device ID for binding (required for SG)")


class TokenResponse(BaseModel):
    """JWT token response."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int = Field(..., description="Access token expiry in seconds")


class RefreshRequest(BaseModel):
    """Token refresh request."""

    refresh_token: str


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def login(request: LoginRequest) -> TokenResponse:
    """
    Authenticate user and return JWT tokens.

    For Security Guards, device_id is required for device binding.
    """
    # TODO: Implement in BE-10
    # 1. Validate credentials
    # 2. Check device binding for SG role
    # 3. Generate access + refresh tokens
    # 4. Log audit event
    raise NotImplementedError("Implement in BE-10")


@router.post("/refresh", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def refresh_token(request: RefreshRequest) -> TokenResponse:
    """
    Refresh access token using refresh token.

    Implements refresh token rotation - old refresh token is invalidated.
    """
    # TODO: Implement in BE-11
    raise NotImplementedError("Implement in BE-11")


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout() -> None:
    """
    Logout and revoke current refresh token.
    """
    # TODO: Implement in BE-11
    raise NotImplementedError("Implement in BE-11")


@router.post("/device/enroll", status_code=status.HTTP_201_CREATED)
async def enroll_device() -> dict:
    """
    Enroll a new device for the current user.

    Required for Security Guards before they can login from a device.
    """
    # TODO: Implement in BE-12
    raise NotImplementedError("Implement in BE-12")


@router.delete("/device/{device_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_device(device_id: str) -> None:
    """
    Revoke a device enrollment.
    """
    # TODO: Implement in BE-12
    raise NotImplementedError("Implement in BE-12")
