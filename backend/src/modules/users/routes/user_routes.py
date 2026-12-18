from fastapi import APIRouter

from src.modules.users.schemas.login import LoginData, LoginResponse
from src.modules.users.services.user_service import login_service

router = APIRouter()


@router.post("/login", response_model=LoginResponse, tags=["Users"])
async def login(data: LoginData):
    return await login_service(data)
