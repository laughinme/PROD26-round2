from fastapi import APIRouter


def get_transactions_router() -> APIRouter:
    from .create import router as create_router
    # from .list import router as list_router
    # from .batch import router as batch_router
    # from .id import get_transaction_id_router
    
    no_prefix_router = APIRouter(
        tags=['Transactions'],
        responses={401: {"description": "Not authorized"}}
    )
    no_prefix_router.include_router(create_router)
    # no_prefix_router.include_router(list_router)
    
    router = APIRouter(prefix='/transactions')

    # router.include_router(batch_router)
    # router.include_router(get_transaction_id_router())
    
    no_prefix_router.include_router(router)
    
    return no_prefix_router
