from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr


class GeneralAdminData(BaseModel):
    email: EmailStr
    password: str
    username: str


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    username: str


class CreateUserData(BaseModel):
    username: str
    email: EmailStr
    password: str
