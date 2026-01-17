"""
Uvicorn entry point.
Run with: python -m server.entry
"""

import uvicorn

from server.config import get_settings


def main() -> None:
    """Run the application with Uvicorn."""
    settings = get_settings()

    uvicorn.run(
        "server.main:create_app",
        factory=True,
        host=settings.host,
        port=settings.port,
        reload=settings.environment == "development",
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
