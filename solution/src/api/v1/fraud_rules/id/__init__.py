from fastapi import APIRouter


def get_fraud_rule_id_router() -> APIRouter:
    from .by_id import router as by_id_router
    
    router = APIRouter(prefix='/{id}')
    
    router.include_router(by_id_router)
    
    return router
