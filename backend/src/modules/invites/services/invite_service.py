from src.db.session import AsyncSessionLocal
from src.modules.invites.repository.invite_repository import (
    InviteData,
    emiting_token,
)


async def emiting_invite_service(data: InviteData):
    async with AsyncSessionLocal() as db:
        invite = await emiting_token(data, db)
        await db.commit()
        return invite
