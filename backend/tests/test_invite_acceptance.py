import asyncio
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from src.db.model_registry import configure_models
from src.modules.identity.domain.enums import WorkspaceMemberRole
from src.modules.invites.models.invite_model import Invite
from src.modules.invites.schemas.invite_schemas import InviteAcceptData
from src.modules.invites.services import invite_service
from src.modules.users.helpers.hash_password import verify_password
from src.modules.users.models.user import User
from src.modules.workspaces.models.workspace import WorkspaceMember


def test_accept_invite_uses_one_transaction(monkeypatch):
    configure_models()
    invite = Invite(
        id=uuid4(),
        email="user@example.com",
        issued_by_id=uuid4(),
        workspace_id=uuid4(),
        role=WorkspaceMemberRole.READER,
        created_at=datetime.now(UTC),
        expires_at=datetime.now(UTC) + timedelta(minutes=5),
    )
    data = InviteAcceptData(
        token="synthetic-token", username="example", password="synthetic-password"
    )
    db = MagicMock()
    db.flush = AsyncMock()
    db.commit = AsyncMock()

    def assign_user_id(entity):
        if isinstance(entity, User):
            entity.id = uuid4()

    db.add.side_effect = assign_user_id
    session = MagicMock()
    session.__aenter__.return_value = db
    session.__aexit__.return_value = False
    find_invite = AsyncMock(return_value=invite)
    find_user_by_email = AsyncMock(return_value=None)
    find_user_by_username = AsyncMock(return_value=None)
    monkeypatch.setattr(invite_service, "AsyncSessionLocal", lambda: session)
    monkeypatch.setattr(invite_service, "find_invite_by_token_hash", find_invite)
    monkeypatch.setattr(invite_service, "find_user_by_email", find_user_by_email)
    monkeypatch.setattr(invite_service, "find_user_by_username", find_user_by_username)

    response = asyncio.run(invite_service.accept_invite_and_create_account(data))

    find_invite.assert_awaited_once_with(
        invite_service.hash_token(data.token), db, for_update=True
    )
    find_user_by_email.assert_awaited_once_with(db, user_email=invite.email)
    find_user_by_username.assert_awaited_once_with(db, username=data.username)
    user, membership = [call.args[0] for call in db.add.call_args_list]
    assert isinstance(user, User)
    assert verify_password(data.password, user.password_hash)
    assert isinstance(membership, WorkspaceMember)
    assert membership.user_id == user.id
    assert membership.workspace_id == invite.workspace_id
    assert membership.role == invite.role
    assert invite.accepted_by_id == user.id
    assert invite.used_at is not None
    assert response.accepted_by_id == user.id
    assert response.issued_by == invite.issued_by_id
    assert response.revoked_at is None
    db.commit.assert_awaited_once()
