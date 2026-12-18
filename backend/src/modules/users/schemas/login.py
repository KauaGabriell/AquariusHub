from pydantic import BaseModel, EmailStr

from src.modules.users.schemas.user import UserPublic


class LoginData(BaseModel):
    email: EmailStr
    password: str


class LoginResponse(BaseModel):
    user: UserPublic
    token: str
