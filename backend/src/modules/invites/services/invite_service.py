from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import AsyncSessionLocal
from src.modules.emails.emails import send_invite_email
from src.modules.invites.helpers.token import hash_token
from src.modules.invites.repository.invite_repository import (
    create_invite,
    find_invite_by_id,
    find_invite_by_token_hash,
    list_active_invites,
)
from src.modules.invites.schemas.invite_schemas import (
    InviteAcceptData,
    InviteAcceptDataResponse,
    InviteAcceptExistingData,
    InviteCreateData,
    InviteCreateResponse,
)
from src.modules.users.dependencies import get_current_user
from src.modules.users.models.user import User
from src.modules.users.repository.user_repository import (
    create_user,
    find_user_by_email,
    find_user_by_username,
)
from src.modules.users.schemas.user import CreateUserData
from src.modules.workspaces.models.workspace import WorkspaceMember
from src.modules.workspaces.repository.workspace_repository import (
    find_workspace_by_id,
    find_workspace_member,
)


async def issue_invite(
    data: InviteCreateData, current_user: Annotated[User, Depends(get_current_user)]
):
    async with AsyncSessionLocal() as db:
        if current_user.general_admin is False:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operação permitida apenas para Admin",
            )

        workspace = await find_workspace_by_id(data.workspace_id, db, for_update=True)
        if not workspace:
            raise HTTPException(status_code=404, detail="Workspace não encontrado")

        now = datetime.now(UTC)
        existing_invites = await list_active_invites(
            workspace_id=data.workspace_id, db=db, invite_email=data.email
        )

        result = await create_invite(data, db, current_user)

        if existing_invites:
            for existing_invite in existing_invites:
                existing_invite.revoked_at = now

        invite = result["invite"]
        token = result["token"]

        await db.commit()

        try:
            await send_invite_email(
                token, data.email, workspace.name, invite.expires_at, invite.id
            )
        except HTTPException:
            invite.revoked_at = now
            await db.commit()
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Falha ao enviar o e-mail",
            )

        return InviteCreateResponse(
            email=invite.email,
            issued_by=current_user.id,
            workspace_id=invite.workspace_id,
            expires_at=invite.expires_at,
        )


async def validate_invite_token(
    token: str, db: AsyncSession, *, for_update: bool = False
):
    token_hash = hash_token(token)
    invite = await find_invite_by_token_hash(token_hash, db, for_update=for_update)
    now = datetime.now(UTC)

    if invite is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Convite não encontrado"
        )

    if invite.expires_at <= now or invite.used_at or invite.revoked_at:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Convite inválido"
        )

    return invite


async def accept_invite_and_create_account(data: InviteAcceptData):
    async with AsyncSessionLocal() as db:
        invite = await validate_invite_token(token=data.token, db=db, for_update=True)
        now = datetime.now(UTC)

        user_data = CreateUserData(
            email=invite.email,
            username=data.username,
            password=data.password,
        )

        user_exist_by_email = await find_user_by_email(db, user_email=user_data.email)
        user_exist_by_username = await find_user_by_username(
            db, username=user_data.username
        )

        if user_exist_by_email or user_exist_by_username:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Usuário já existe"
            )

        user = await create_user(db, user_data)
        membership = WorkspaceMember(
            user_id=user.id,
            workspace_id=invite.workspace_id,
            role=invite.role,
            active=True,
        )
        db.add(membership)
        invite.accepted_by_id = user.id
        invite.used_at = now

        await db.commit()
        return InviteAcceptDataResponse(
            id=invite.id,
            email=invite.email,
            issued_by=invite.issued_by_id,
            accepted_by_id=invite.accepted_by_id,
            workspace_id=invite.workspace_id,
            revoked_at=invite.revoked_at,
            used_at=invite.used_at,
            created_at=invite.created_at,
            expires_at=invite.expires_at,
        )


async def accept_invite_for_existing_user(
    data: InviteAcceptExistingData,
    current_user: Annotated[User, Depends(get_current_user)],
):
    async with AsyncSessionLocal() as db:
        invite = await validate_invite_token(token=data.token, db=db, for_update=True)
        now = datetime.now(UTC)

        if current_user.email != invite.email:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Não autorizado. Faça login para continuar",
            )

        membership = await find_workspace_member(
            user_id=current_user.id, workspace_id=invite.workspace_id, db=db
        )

        if membership is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Esse usuário já pertence a esse workspace",
            )

        membership = WorkspaceMember(
            user_id=current_user.id,
            workspace_id=invite.workspace_id,
            role=invite.role,
            active=True,
        )
        db.add(membership)
        invite.accepted_by_id = current_user.id
        invite.used_at = now

        await db.commit()
        return InviteAcceptDataResponse(
            id=invite.id,
            email=invite.email,
            issued_by=invite.issued_by_id,
            accepted_by_id=invite.accepted_by_id,
            workspace_id=invite.workspace_id,
            revoked_at=invite.revoked_at,
            used_at=invite.used_at,
            created_at=invite.created_at,
            expires_at=invite.expires_at,
        )


async def revoke_invite(
    invite_id: UUID,
    current_user: Annotated[User, Depends(get_current_user)],
):

    async with AsyncSessionLocal() as db:
        now = datetime.now(UTC)
        if current_user.general_admin is not True:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operação permitida apenas para Admin",
            )

        invite = await find_invite_by_id(invite_id, db=db)

        if not invite:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Convite não encontrado"
            )

        invite.revoked_at = now
        await db.commit()
        return
