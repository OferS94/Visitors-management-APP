"""
Route registration.
All API routers are registered here.
"""

from fastapi import FastAPI

from server.constants import API_V1_PREFIX


def register_routes(app: FastAPI) -> None:
    """Register all API routes."""
    
    # -------------------------------------------------------------------------
    # Health Check (no prefix)
    # -------------------------------------------------------------------------
    from server.api.root.views import router as root_router
    app.include_router(root_router, tags=["Health"])

    # -------------------------------------------------------------------------
    # API v1 Routes
    # -------------------------------------------------------------------------
    
    # Auth - BE-10, BE-11, BE-12
    # from server.api.auth.views import router as auth_router
    # app.include_router(auth_router, prefix=f"{API_V1_PREFIX}/auth", tags=["Authentication"])

    # Users - Admin management
    # from server.api.users.views import router as users_router
    # app.include_router(users_router, prefix=f"{API_V1_PREFIX}/users", tags=["Users"])

    # Sites - BE-22
    # from server.api.sites.views import router as sites_router
    # app.include_router(sites_router, prefix=f"{API_V1_PREFIX}/sites", tags=["Sites"])

    # Branches - BE-22
    # from server.api.branches.views import router as branches_router
    # app.include_router(branches_router, prefix=f"{API_V1_PREFIX}/branches", tags=["Branches"])

    # Visitors - BE-20
    # from server.api.visitors.views import router as visitors_router
    # app.include_router(visitors_router, prefix=f"{API_V1_PREFIX}/visitors", tags=["Visitors"])

    # Workers - BE-21
    # from server.api.workers.views import router as workers_router
    # app.include_router(workers_router, prefix=f"{API_V1_PREFIX}/workers", tags=["Workers"])

    # Visits - BE-23, BE-29
    # from server.api.visits.views import router as visits_router
    # app.include_router(visits_router, prefix=f"{API_V1_PREFIX}/visits", tags=["Visits"])

    # Visit Groups - BE-24
    # from server.api.visit_groups.views import router as visit_groups_router
    # app.include_router(visit_groups_router, prefix=f"{API_V1_PREFIX}/visit-groups", tags=["Visit Groups"])

    # Approvals - BE-25, BE-26, BE-27
    # from server.api.approvals.views import router as approvals_router
    # app.include_router(approvals_router, prefix=f"{API_V1_PREFIX}/approvals", tags=["Approvals"])

    # Central Command - BE-28
    # from server.api.cc.views import router as cc_router
    # app.include_router(cc_router, prefix=f"{API_V1_PREFIX}/cc", tags=["Central Command"])

    # Lookup - BE-30
    # from server.api.lookup.views import router as lookup_router
    # app.include_router(lookup_router, prefix=f"{API_V1_PREFIX}/lookup", tags=["Lookup"])

    # Files - BE-40, BE-41, BE-42, BE-43
    # from server.api.files.views import router as files_router
    # app.include_router(files_router, prefix=f"{API_V1_PREFIX}/files", tags=["Files"])

    # Audit - Read-only admin
    # from server.api.audit.views import router as audit_router
    # app.include_router(audit_router, prefix=f"{API_V1_PREFIX}/audit", tags=["Audit"])

    # WebSocket - BE-50, BE-51, BE-52, BE-53
    # from server.api.ws.views import router as ws_router
    # app.include_router(ws_router, prefix=f"{API_V1_PREFIX}/ws", tags=["WebSocket"])
