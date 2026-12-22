from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from src.modules.invites.schemas.invite_schemas import (
    InviteAcceptData,
    InviteAcceptDataResponse,
    InviteAcceptExistingData,
    InviteCreateData,
    InviteCreateResponse,
)
from src.modules.invites.services import invite_service
from src.modules.users.dependencies import get_current_user
from src.modules.users.models.user import User

router = APIRouter(tags=["Invites"])


@router.post(
    "",
    response_model=InviteCreateResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Issue an invitation and send an email",
)
async def emiting_invite(
    data: InviteCreateData, current_user: Annotated[User, Depends(get_current_user)]
):
    return await invite_service.emiting_invite_service(data, current_user)


@router.post(
    "/accept",
    response_model=InviteAcceptDataResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Accept an invitation and create an account",
)
async def accept_invite(data: InviteAcceptData):
    return await invite_service.accept_invite_and_create_account(data)


@router.post(
    "/accept-existing",
    response_model=InviteAcceptDataResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Accept an invitation with an existing account",
)
async def accept_existing_invite(
    data: InviteAcceptExistingData,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return await invite_service.accept_invite_for_existing_user(data, current_user)


@router.patch(
    "/{invite_id}/revoke",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Revoke an invitation",
)
async def revoke_invite(
    invite_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
):
    return await invite_service.revoke_invite(invite_id, current_user)
