from fastapi import APIRouter

router = APIRouter()

@router.get('/')
@router.get('/ping')
async def ping():
    return {'status': 'operating'}

