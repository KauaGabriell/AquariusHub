from typing import Annotated

from fastapi import Depends, HTTPException

from src.db.session import AsyncSessionLocal
from src.modules.invites.repository.invite_repository import emiting_invite
from src.modules.invites.schemas.invite_schemas import (
    InviteCreateData,
    InviteCreateResponse,
)
from src.modules.users.dependencies import get_current_user
from src.modules.users.models.user import User


async def emiting_invite_service(
    data: InviteCreateData, current_user: Annotated[User, Depends(get_current_user)]
):
    async with AsyncSessionLocal() as db:
        if current_user.general_admin is False:
            raise HTTPException(
                status_code=403, detail="Operação permitida apenas para Admin"
            )

        result = await emiting_invite(data, db, current_user)
        invite = result["invite"]
        token = result["token"]

        await db.commit()
        return InviteCreateResponse(
            email=invite.email,
            issued_by=current_user.id,
            workspace_id=invite.workspace_id,
            expires_at=invite.expires_at,
        )
