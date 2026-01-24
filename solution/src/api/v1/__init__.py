from fastapi import APIRouter


def get_v1_router() -> APIRouter:
    from .status import router as status_router
    from .auth import get_auth_routers
    from .users import get_users_router
    from .fraud_rules import get_fraud_rules_router
    from .transactions import get_transactions_router
    from .stats import get_stats_router
    
    router = APIRouter(prefix='/v1')

    router.include_router(status_router)
    router.include_router(get_auth_routers())
    router.include_router(get_users_router())
    router.include_router(get_fraud_rules_router())
    router.include_router(get_transactions_router())
    router.include_router(get_stats_router())
    
    return router
