from typing import Annotated

from fastapi import Depends, HTTPException

from src.db.session import AsyncSessionLocal
from src.modules.users.dependencies import get_current_user
from src.modules.users.models.user import User
from src.modules.workspaces.repository.workspace_repository import (
    create_workspace_repository,
    find_workspace_by_name,
)
from src.modules.workspaces.schemas.workspace_schema import (
    WorkspacePublic,
    WorskpaceData,
)


async def create_workspace_service(
    data: WorskpaceData,
    current_user: Annotated[User, Depends(get_current_user)],
):
    async with AsyncSessionLocal() as db:
        if not data:
            raise HTTPException("Dados inválidos")

        if current_user.general_admin is False:
            raise HTTPException(
                status_code=403,
                detail="Operação permitida apenas para admin",
            )

        workspace_exist = await find_workspace_by_name(data.name, db)

        if workspace_exist:
            raise HTTPException(
                status_code=400,
                detail="Já existe um Workspace com esse nome. Insira outro",
            )

        workspace = await create_workspace_repository(
            data=data, current_user=current_user, db=db
        )
        await db.commit()
        return WorkspacePublic(
            id=workspace.id,
            created_by=current_user.id,
            name=workspace.name,
        )
