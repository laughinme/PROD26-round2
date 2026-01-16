from typing import Annotated
from fastapi import APIRouter, Depends

from core.config import config
from core.security import auth_user
from domain.users import UserModel
from database.relational_db import User

router = APIRouter()


@router.get(
    path="/",
    response_model=UserModel,
)
async def get_profile(
    user: Annotated[User, Depends(auth_user)],
):
    
    return user
