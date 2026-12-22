import asyncio
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import HTTPException

from src.modules.identity.domain.enums import WorkspaceMemberRole
from src.modules.invites.schemas.invite_schemas import InviteCreateData
from src.modules.invites.services import invite_service


def test_failed_email_revokes_invite(monkeypatch: pytest.MonkeyPatch):
    workspace_id = uuid4()
    data = InviteCreateData(
        email="user@example.com",
        workspace_id=workspace_id,
        role=WorkspaceMemberRole.READER,
    )
    user = SimpleNamespace(id=uuid4(), general_admin=True)
    workspace = SimpleNamespace(name="Example Workspace")
    invite = SimpleNamespace(
        id=uuid4(),
        email=data.email,
        workspace_id=workspace_id,
        expires_at=datetime.now(UTC),
        revoked_at=None,
    )

    commits = []

    async def record_commit():
        commits.append(invite.revoked_at)

    db = AsyncMock()
    db.commit.side_effect = record_commit
    session = MagicMock()
    session.__aenter__.return_value = db
    session.__aexit__.return_value = False
    send = AsyncMock(side_effect=HTTPException(status_code=503, detail="Send failed"))

    monkeypatch.setattr(invite_service, "AsyncSessionLocal", lambda: session)
    monkeypatch.setattr(
        invite_service, "find_workspace_by_id", AsyncMock(return_value=workspace)
    )
    monkeypatch.setattr(
        invite_service,
        "create_invite",
        AsyncMock(return_value={"invite": invite, "token": "synthetic-token"}),
    )
    monkeypatch.setattr(
        invite_service, "list_active_invites", AsyncMock(return_value=[])
    )
    monkeypatch.setattr(invite_service, "send_invite_email", send)

    with pytest.raises(HTTPException) as error:
        asyncio.run(invite_service.issue_invite(data, user))

    assert error.value.status_code == 503
    assert db.commit.await_count == 2
    assert commits == [None, invite.revoked_at]
    assert invite.revoked_at is not None
    assert invite.revoked_at.tzinfo is UTC
    send.assert_awaited_once_with(
        "synthetic-token", data.email, workspace.name, invite.expires_at, invite.id
    )


def test_resend_revokes_previous_invites_in_same_commit(
    monkeypatch: pytest.MonkeyPatch,
):
    data = InviteCreateData(
        email="user@example.com", workspace_id=uuid4(), role=WorkspaceMemberRole.READER
    )
    user = SimpleNamespace(id=uuid4(), general_admin=True)
    workspace = SimpleNamespace(name="Example Workspace")
    previous = [SimpleNamespace(revoked_at=None) for _ in range(2)]
    invite = SimpleNamespace(
        id=uuid4(),
        email=data.email,
        workspace_id=data.workspace_id,
        expires_at=datetime.now(UTC),
        revoked_at=None,
    )
    db = AsyncMock()
    session = MagicMock()
    session.__aenter__.return_value = db
    session.__aexit__.return_value = False
    find_previous = AsyncMock(return_value=previous)
    send = AsyncMock()
    monkeypatch.setattr(invite_service, "AsyncSessionLocal", lambda: session)
    monkeypatch.setattr(invite_service, "list_active_invites", find_previous)
    monkeypatch.setattr(
        invite_service, "find_workspace_by_id", AsyncMock(return_value=workspace)
    )
    monkeypatch.setattr(
        invite_service,
        "create_invite",
        AsyncMock(return_value={"invite": invite, "token": "synthetic-token"}),
    )
    monkeypatch.setattr(invite_service, "send_invite_email", send)

    def check_revocations():
        assert all(item.revoked_at is not None for item in previous)
        assert invite.revoked_at is None

    db.commit.side_effect = check_revocations
    response = asyncio.run(invite_service.issue_invite(data, user))
    find_previous.assert_awaited_once_with(
        workspace_id=data.workspace_id, db=db, invite_email=data.email
    )
    db.commit.assert_awaited_once()
    send.assert_awaited_once_with(
        "synthetic-token", data.email, workspace.name, invite.expires_at, invite.id
    )
    assert response.workspace_id == data.workspace_id
