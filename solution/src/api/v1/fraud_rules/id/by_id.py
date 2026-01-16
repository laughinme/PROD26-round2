from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Path, status

from core.security import auth_user, require
from database.relational_db import User
from domain.users import UserModel, UserRole, UserUpdateRequest
from service.users import UserService, get_user_service

router = APIRouter()

