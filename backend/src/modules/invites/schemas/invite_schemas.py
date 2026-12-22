from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr

from src.modules.identity.domain.enums import WorkspaceMemberRole

# DATAS


class InviteCreateData(BaseModel):
    email: EmailStr
    workspace_id: UUID
    role: WorkspaceMemberRole


class InviteAcceptData(BaseModel):
    token: str
    username: str
    password: str


class InviteAcceptExistingData(BaseModel):
    token: str


# RESPONSES


class InviteCreateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: EmailStr
    issued_by: UUID
    workspace_id: UUID
    expires_at: datetime


class InviteAcceptDataResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    email: EmailStr
    issued_by: UUID
    accepted_by_id: UUID
    workspace_id: UUID
    used_at: datetime
    created_at: datetime
    expires_at: datetime
    revoked_at: datetime | None
