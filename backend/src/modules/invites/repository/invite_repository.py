from datetime import UTC, datetime, timedelta
from typing import Annotated
from uuid import UUID

from fastapi import Depends
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.dependencies import get_db
from src.modules.identity.domain.enums import WorkspaceMemberRole
from src.modules.invites.helpers.token import generate_token
from src.modules.invites.models.invite_model import Invite
from src.modules.users.models.user import User


class InviteData(BaseModel):
    issued_by_id: UUID
    email: EmailStr
    accepted_by_id: UUID | None = None
    workspace_id: UUID
    role: WorkspaceMemberRole


async def emiting_token(data: InviteData, db: Annotated[AsyncSession, Depends(get_db)]):
    now = datetime.now(UTC)
    expires_at = now + timedelta(minutes=5)

    gen_token = generate_token()  # RETURN TOKEN AND TOKEN_HASH
    token_hash = gen_token.get("token_hash")
    token = gen_token.get("token")

    result = await db.execute(select(User).where(User.id == data.issued_by_id))

    user = result.scalar()
    if not user:
        raise ValueError("Usuário não encontrado")

    invite = Invite(
        email=data.email,
        issued_by_id=data.issued_by_id,
        workspace_id=data.workspace_id,
        role=data.role,
        expires_at=expires_at,
        accepted_by_id=data.accepted_by_id,
        token_hash=token_hash,
    )

    db.add(invite)
    await db.flush()
    return {"invite": invite, "token": token}
