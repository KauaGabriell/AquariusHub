from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.modules.users.dependencies import get_current_user
from src.modules.users.models.user import User
from src.modules.workspaces.schemas.workspace_schema import (
    WorkspacePublic,
    WorskpaceData,
)
from src.modules.workspaces.services.workspace_service import create_workspace_service

router = APIRouter(tags=["Workspaces"])


@router.post(
    "",
    response_model=WorkspacePublic,
    status_code=status.HTTP_201_CREATED,
    summary="Create a workspace",
)
async def create_workspace(
    data: WorskpaceData, current_user: Annotated[User, Depends(get_current_user)]
):
    return await create_workspace_service(data, current_user)
