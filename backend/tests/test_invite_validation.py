import asyncio
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import HTTPException

from src.modules.identity.domain.enums import WorkspaceMemberRole
from src.modules.invites.models.invite_model import Invite
from src.modules.invites.schemas.invite_schemas import InviteAcceptData
from src.modules.invites.services import invite_service


@pytest.mark.parametrize("state", ["missing", "expired", "used", "revoked"])
def test_accept_rejects_invalid_invite_without_writes(monkeypatch, state):
    now = datetime.now(UTC)
    invite = None
    if state != "missing":
        invite = Invite(
            id=uuid4(),
            email="invitee@example.com",
            workspace_id=uuid4(),
            issued_by_id=uuid4(),
            role=WorkspaceMemberRole.READER,
            expires_at=now + timedelta(minutes=5),
        )
        if state == "expired":
            invite.expires_at = now - timedelta(seconds=1)
        elif state == "used":
            invite.used_at = now
        elif state == "revoked":
            invite.revoked_at = now

    db = MagicMock()
    db.commit = AsyncMock()
    session = MagicMock()
    session.__aenter__.return_value = db
    session.__aexit__.return_value = False
    find_invite = AsyncMock(return_value=invite)
    create_user = AsyncMock()
    monkeypatch.setattr(invite_service, "AsyncSessionLocal", lambda: session)
    monkeypatch.setattr(invite_service, "find_invite_by_token_hash", find_invite)
    monkeypatch.setattr(invite_service, "create_user", create_user)

    data = InviteAcceptData(
        token="synthetic-token", username="example", password="synthetic-password"
    )
    with pytest.raises(HTTPException) as error:
        asyncio.run(invite_service.accept_invite_and_create_account(data))

    assert error.value.status_code == (404 if state == "missing" else 400)
    find_invite.assert_awaited_once_with(
        invite_service.hash_token(data.token), db, for_update=True
    )
    create_user.assert_not_awaited()
    db.add.assert_not_called()
    db.commit.assert_not_awaited()
