from fastapi import APIRouter


def get_me_router() -> APIRouter:
    
    # Common router for all child paths
    common_router = APIRouter(prefix='/me')
    
    return common_router
