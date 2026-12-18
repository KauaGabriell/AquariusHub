from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr

from src.modules.identity.domain.enums import WorkspaceMemberRole


class InviteCreateData(BaseModel):
    email: EmailStr
    workspace_id: UUID
    role: WorkspaceMemberRole


class InviteCreateResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    email: EmailStr
    issued_by: UUID
    workspace_id: UUID
    expires_at: datetime
