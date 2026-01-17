"""
API router aggregator.
All route modules are included here.
"""

from fastapi import APIRouter

from app.api.routes import (
    auth,
    # branches,
    # visitors,
    # workers,
    # visits,
    # visit_groups,
    # approvals,
    # cc,
    # lookup,
    # files,
    # audit,
    # realtime_ws,
)

api_router = APIRouter()

# Auth routes (no prefix, includes /login, /refresh, etc.)
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])

# # Site management
# api_router.include_router(sites.router, prefix="/sites", tags=["Sites"])
# api_router.include_router(branches.router, prefix="/branches", tags=["Branches"])

# # Visitor management
# api_router.include_router(visitors.router, prefix="/visitors", tags=["Visitors"])
# api_router.include_router(workers.router, prefix="/workers", tags=["Workers"])

# # Visit lifecycle
# api_router.include_router(visits.router, prefix="/visits", tags=["Visits"])
# api_router.include_router(visit_groups.router, prefix="/visit-groups", tags=["Visit Groups"])

# # Approval workflow
# api_router.include_router(approvals.router, prefix="/approvals", tags=["Approvals"])
# api_router.include_router(cc.router, prefix="/cc", tags=["Central Command"])

# # SG operations
# api_router.include_router(lookup.router, prefix="/lookup", tags=["ID Lookup"])

# # File management
# api_router.include_router(files.router, prefix="/files", tags=["Files"])

# # Audit (admin only)
# api_router.include_router(audit.router, prefix="/audit", tags=["Audit"])

# # WebSocket for real-time
# api_router.include_router(realtime_ws.router, prefix="/ws", tags=["WebSocket"])
