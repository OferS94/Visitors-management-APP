"""
Dependency Injection Container using dependency-injector.
Centralizes all dependency wiring for the application.
"""

from dependency_injector import containers, providers

from server.config import Settings


class Container(containers.DeclarativeContainer):
    """Application dependency injection container."""

    # -------------------------------------------------------------------------
    # Configuration
    # -------------------------------------------------------------------------
    config = providers.Singleton(Settings)

    # -------------------------------------------------------------------------
    # Adapters (External Services)
    # -------------------------------------------------------------------------
    # TODO: BE-10 - Add JWTAuthAdapter
    # jwt_adapter = providers.Singleton(
    #     JWTAuthAdapter,
    #     secret_key=config.provided.jwt_secret_key,
    #     algorithm=config.provided.jwt_algorithm,
    # )

    # TODO: BE-40 - Add S3StorageAdapter
    # storage_adapter = providers.Singleton(
    #     S3StorageAdapter,
    #     access_key=config.provided.aws_access_key_id,
    #     secret_key=config.provided.aws_secret_access_key,
    #     region=config.provided.aws_region,
    #     bucket=config.provided.s3_bucket_name,
    # )

    # TODO: BE-20 - Add CryptoAdapter
    # crypto_adapter = providers.Singleton(
    #     CryptoAdapter,
    #     encryption_key=config.provided.field_encryption_key,
    #     hmac_key=config.provided.hmac_secret_key,
    # )

    # -------------------------------------------------------------------------
    # Database (Unit of Work)
    # -------------------------------------------------------------------------
    # TODO: BE-2 - Add database connection pool
    # db_pool = providers.Singleton(
    #     create_pool,
    #     dsn=config.provided.database_url,
    #     min_size=config.provided.postgres_pool_min,
    #     max_size=config.provided.postgres_pool_max,
    # )

    # TODO: BE-3 - Add UnitOfWork factory
    # unit_of_work = providers.Factory(
    #     UnitOfWork,
    #     pool=db_pool,
    # )

    # -------------------------------------------------------------------------
    # Handlers (Business Logic)
    # -------------------------------------------------------------------------
    # TODO: BE-10 - Add AuthHandler
    # auth_handler = providers.Factory(
    #     AuthHandler,
    #     uow=unit_of_work,
    #     jwt_adapter=jwt_adapter,
    # )

    # TODO: BE-23 - Add VisitsHandler
    # visits_handler = providers.Factory(
    #     VisitsHandler,
    #     uow=unit_of_work,
    # )

    # ... more handlers will be added as we implement tickets


# Global container instance
container = Container()


def get_container() -> Container:
    """Get the global container instance."""
    return container


def init_container() -> Container:
    """Initialize and wire the container."""
    # Only wire modules that actually exist
    # Add more modules here as they are implemented
    container.wire(
        modules=[
            "server.api.root.views",
            # TODO: Uncomment as modules are implemented:
            # "server.api.auth.views",
            # "server.api.users.views",
            # "server.api.sites.views",
            # "server.api.branches.views",
            # "server.api.visitors.views",
            # "server.api.workers.views",
            # "server.api.visits.views",
            # "server.api.visit_groups.views",
            # "server.api.approvals.views",
            # "server.api.cc.views",
            # "server.api.lookup.views",
            # "server.api.files.views",
            # "server.api.audit.views",
            # "server.api.ws.views",
        ]
    )
    return container
