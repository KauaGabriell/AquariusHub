from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from pydantic import EmailStr
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.dependencies import get_db
from src.modules.invites.helpers.token import generate_token
from src.modules.invites.models.invite_model import Invite
from src.modules.invites.schemas.invite_schemas import (
    InviteCreateData,
)
from src.modules.users.dependencies import get_current_user
from src.modules.users.models.user import User


async def create_invite(
    data: InviteCreateData,
    db: Annotated[
        AsyncSession,
        Depends(get_db),
    ],
    current_user: Annotated[User, Depends(get_current_user)],
):
    now = datetime.now(UTC)
    expires_at = now + timedelta(days=1)

    gen_token = generate_token()  # RETURN TOKEN AND TOKEN_HASH
    token_hash = gen_token.get("token_hash")
    token = gen_token.get("token")

    invite = Invite(
        email=data.email,
        issued_by_id=current_user.id,
        workspace_id=data.workspace_id,
        role=data.role,
        expires_at=expires_at,
        accepted_by_id=None,
        token_hash=token_hash,
    )

    db.add(invite)
    await db.flush()
    return {"invite": invite, "token": token}


async def find_invite_by_token_hash(
    token_hash: str,
    db: Annotated[AsyncSession, Depends(get_db)],
    *,
    for_update: bool = False,
):
    query = select(Invite).where(Invite.token_hash == token_hash)
    if for_update:
        query = query.with_for_update()
    result = await db.execute(query)
    invite = result.scalar_one_or_none()
    return invite


async def find_invite_by_id(
    invite_id: UUID, db: Annotated[AsyncSession, Depends(get_db)]
):
    result = await db.execute(select(Invite).where(Invite.id == invite_id))
    invite = result.scalar_one_or_none()
    return invite


async def list_active_invites(
    workspace_id: UUID,
    invite_email: EmailStr,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    now = datetime.now(UTC)
    result = await db.execute(
        select(Invite).where(
            and_(
                Invite.workspace_id == workspace_id,
                Invite.email == invite_email,
                Invite.used_at.is_(None),
                Invite.revoked_at.is_(None),
                Invite.expires_at > now,
            )
        )
    )
    invites = result.scalars().all()
    return invites
