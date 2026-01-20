from fastapi import APIRouter


def get_users_router() -> APIRouter:
    from .me import get_me_router
    from .manage_admin import router as manage_admin_router
    from .id import get_user_id_router
    
    no_prefix_router = APIRouter()
    no_prefix_router.include_router(manage_admin_router)
    
    router = APIRouter(
        prefix='/users',
        tags=['Users'],
        responses={401: {"description": "Not authorized"}}
    )

    router.include_router(get_me_router())
    router.include_router(get_user_id_router())
    
    no_prefix_router.include_router(router)
    
    return router
