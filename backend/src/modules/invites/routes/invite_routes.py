from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.modules.invites.schemas.invite_schemas import (
    InviteAcceptData,
    InviteCreateData,
    InviteCreateResponse,
)
from src.modules.invites.services.invite_service import (
    accept_invite_and_create_account,
    emiting_invite_service,
)
from src.modules.users.dependencies import get_current_user
from src.modules.users.models.user import User

router = APIRouter()


@router.post(
    "", response_model=InviteCreateResponse, status_code=status.HTTP_201_CREATED
)
async def emiting_invite(
    data: InviteCreateData, current_user: Annotated[User, Depends(get_current_user)]
):
    return await emiting_invite_service(data, current_user)


@router.post("/accept", status_code=status.HTTP_201_CREATED)
async def accept_invite(data: InviteAcceptData):
    return await accept_invite_and_create_account(data)
