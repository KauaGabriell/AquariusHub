from typing import Annotated
from uuid import UUID

from fastapi import Depends
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.dependencies import get_db
from src.modules.users.dependencies import get_current_user
from src.modules.users.models.user import User
from src.modules.workspaces.models import Workspace
from src.modules.workspaces.models.workspace import WorkspaceMember
from src.modules.workspaces.schemas.workspace_schema import WorskpaceData


async def create_workspace_repository(
    data: WorskpaceData,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):

    workspace = Workspace(name=data.name, user_id=current_user.id)

    db.add(workspace)
    await db.flush()
    return workspace


async def find_workspace_by_name(
    name: str, db: Annotated[AsyncSession, Depends(get_db)]
):
    result = await db.execute(select(Workspace).where(Workspace.name == name))
    workspace = result.scalars().all()
    return workspace


async def find_workspace_by_id(
    workspace_id: UUID,
    db: Annotated[AsyncSession, Depends(get_db)],
    *,
    for_update: bool = False,
):
    query = select(Workspace).where(Workspace.id == workspace_id)
    if for_update:
        query = query.with_for_update()
    result = await db.execute(query)
    workspace = result.scalars().one_or_none()
    return workspace


async def find_workspace_member(
    user_id: UUID, workspace_id: UUID, db: Annotated[AsyncSession, Depends(get_db)]
):
    result = await db.execute(
        select(WorkspaceMember).where(
            and_(
                WorkspaceMember.workspace_id == workspace_id,
                WorkspaceMember.user_id == user_id,
            )
        )
    )

    membership = result.scalar_one_or_none()
    return membership
