from uuid import UUID

from pydantic import BaseModel, ConfigDict


class WorskpaceData(BaseModel):
    name: str


class WorkspacePublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    created_by: UUID
