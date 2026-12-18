from typing import Annotated

from fastapi import Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.dependencies import get_db
from src.modules.users.helpers import hash_password
from src.modules.users.models.user import User


class GeneralAdminData(BaseModel):
    email: EmailStr
    password: str
    username: str


class GeneralAdminAlreadyExistsError(Exception):
    pass


async def bootstrap_general_admin(
    general_admin_data: GeneralAdminData,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(User).where(User.general_admin == True))
    password_hashed = hash_password.hash_password(general_admin_data.password)

    admin_exists = result.scalar()

    if admin_exists:
        print("Admin Geral existente!")
        raise GeneralAdminAlreadyExistsError("Admin Geral já existe na aplicação!")

    general_admin = {
        "username": general_admin_data.username,
        "email": general_admin_data.email,
        "password": password_hashed,
    }

    admin = User(
        username=general_admin["username"],
        email=general_admin["email"],
        password_hash=general_admin["password"],
        general_admin=True,
    )

    db.add(admin)
    await db.flush()
    return admin
