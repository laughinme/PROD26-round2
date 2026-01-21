from fastapi import APIRouter


def get_transaction_id_router() -> APIRouter:
    from .get import router as get_router
    
    router = APIRouter()
    
    router.include_router(get_router)
    
    return router
