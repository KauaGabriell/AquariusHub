import asyncio
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from src.modules.identity.domain.enums import WorkspaceMemberRole
from src.modules.invites.models.invite_model import Invite
from src.modules.invites.routes import invite_routes
from src.modules.invites.schemas.invite_schemas import (
    InviteAcceptDataResponse,
    InviteAcceptExistingData,
)
from src.modules.invites.services import invite_service
from src.modules.users.models.user import User
from src.modules.workspaces.models.workspace import WorkspaceMember


@pytest.mark.parametrize("case", ["valid", "wrong_email", "already_member"])
def test_existing_user_acceptance(monkeypatch, case):
    now = datetime.now(UTC)
    invite = Invite(
        id=uuid4(),
        email="invitee@example.com",
        issued_by_id=uuid4(),
        workspace_id=uuid4(),
        role=WorkspaceMemberRole.READER,
        created_at=now,
        expires_at=now + timedelta(minutes=5),
    )
    user = User(
        id=uuid4(),
        email="other@example.com" if case == "wrong_email" else invite.email,
    )
    db = MagicMock()
    db.commit = AsyncMock()
    session = MagicMock()
    session.__aenter__.return_value = db
    session.__aexit__.return_value = False
    validate = AsyncMock(return_value=invite)
    membership = WorkspaceMember(user_id=user.id, workspace_id=invite.workspace_id)
    find_membership = AsyncMock(
        return_value=membership if case == "already_member" else None
    )
    monkeypatch.setattr(invite_service, "AsyncSessionLocal", lambda: session)
    monkeypatch.setattr(invite_service, "validate_invite_token", validate)
    monkeypatch.setattr(invite_service, "find_workspace_member", find_membership)
    data = InviteAcceptExistingData(token="synthetic-token")

    if case == "valid":
        response = asyncio.run(
            invite_service.accept_invite_for_existing_user(data, user)
        )
        added = db.add.call_args.args[0]
        assert isinstance(added, WorkspaceMember)
        assert added.user_id == user.id
        assert added.workspace_id == invite.workspace_id
        assert added.role == invite.role
        assert response.accepted_by_id == user.id
        assert invite.used_at is not None
        db.commit.assert_awaited_once()
    else:
        with pytest.raises(HTTPException) as error:
            asyncio.run(invite_service.accept_invite_for_existing_user(data, user))
        assert error.value.status_code == (401 if case == "wrong_email" else 409)
        db.add.assert_not_called()
        db.commit.assert_not_awaited()
        assert invite.used_at is None
        if case == "wrong_email":
            find_membership.assert_not_awaited()
    validate.assert_awaited_once_with(token=data.token, db=db, for_update=True)


def test_existing_accept_route_requires_authentication(monkeypatch):
    app = FastAPI()
    app.include_router(invite_routes.router, prefix="/invites")
    user = User(id=uuid4(), email="invitee@example.com")
    now = datetime.now(UTC)
    response = InviteAcceptDataResponse(
        id=uuid4(),
        email=user.email,
        issued_by=uuid4(),
        accepted_by_id=user.id,
        workspace_id=uuid4(),
        used_at=now,
        created_at=now,
        expires_at=now + timedelta(minutes=5),
        revoked_at=None,
    )
    service = AsyncMock(return_value=response)
    monkeypatch.setattr(invite_service, "accept_invite_for_existing_user", service)
    with TestClient(app) as client:
        assert (
            client.post("/invites/accept-existing", json={"token": "test"}).status_code
            == 401
        )
        service.assert_not_awaited()
        app.dependency_overrides[invite_routes.get_current_user] = lambda: user
        result = client.post("/invites/accept-existing", json={"token": "test"})
    assert result.status_code == 201
    service.assert_awaited_once()
    assert service.await_args.args[0].token == "test"
    assert service.await_args.args[1] is user
