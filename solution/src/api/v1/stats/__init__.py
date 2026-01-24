from fastapi import APIRouter


def get_stats_router() -> APIRouter:
    from .dashboard import router as dashboard_router
    from .risks import router as risks_router
    
    router = APIRouter(
        prefix="/stats",
        tags=["Statistics"],
        responses={401: {"description": "Not authorized"}},
    )

    router.include_router(dashboard_router)
    router.include_router(risks_router)

    return router
