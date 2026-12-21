from typing import Annotated

from fastapi import Depends
from pydantic import EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.dependencies import get_db
from src.modules.users.helpers.hash_password import hash_password
from src.modules.users.models.user import User
from src.modules.users.schemas.user import CreateUserData, GeneralAdminData


class GeneralAdminAlreadyExistsError(Exception):
    pass


async def bootstrap_general_admin(
    general_admin_data: GeneralAdminData,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(select(User).where(User.general_admin == True))
    password_hashed = hash_password(general_admin_data.password)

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


async def find_user_by_email(db: AsyncSession, user_email: EmailStr):
    result = await db.execute(select(User).where(User.email == user_email))

    user = result.scalars().one_or_none()

    await db.flush()
    return user


async def find_user_by_id(db: AsyncSession, user_id: str):
    result = await db.execute(select(User).where(User.id == user_id))

    user = result.scalars().all()
    await db.flush()
    return user


async def find_user_by_username(db: AsyncSession, username: str):
    result = await db.execute(select(User).where(User.username == username))
    user = result.scalar_one_or_none()
    await db.flush()
    return user


async def create_user(db: AsyncSession, data: CreateUserData):
    password_hashed = hash_password(data.password)

    user = User(email=data.email, password_hash=password_hashed, username=data.username)

    db.add(user)
    await db.flush()
    return user
