from datetime import UTC, datetime, timedelta

import jwt
from fastapi import HTTPException

from src.core.config import settings
from src.db.session import AsyncSessionLocal
from src.modules.users.helpers.hash_password import verify_password
from src.modules.users.repository.user_repository import (
    bootstrap_general_admin,
    find_user_by_email,
)
from src.modules.users.schemas.login import LoginData, LoginResponse
from src.modules.users.schemas.user import GeneralAdminData, UserPublic


async def bootstrap_general_admin_service(
    general_admin_data: GeneralAdminData,
):
    async with AsyncSessionLocal() as db:
        admin = await bootstrap_general_admin(general_admin_data, db)
        await db.commit()
    return admin


async def login_service(data: LoginData) -> LoginResponse:
    expires_at = datetime.now(UTC) + timedelta(minutes=15)
    async with AsyncSessionLocal() as db:
        user = await find_user_by_email(db, user_email=data.email)

    if not user:
        raise HTTPException(status_code=404, detail="Usuário não encontrado")

    password_match = verify_password(
        password=data.password, password_hashed=user.password_hash
    )

    if not password_match:
        raise HTTPException(status_code=403, detail="Credenciais Inválidas")

    payload = {
        "sub": str(user.id),
        "role_admin": user.general_admin,
        "exp": expires_at,
    }

    token = jwt.encode(payload=payload, key=settings.JWT_SECRET, algorithm="HS256")
    return LoginResponse(user=UserPublic.model_validate(user), token=token)
