import asyncio
import os
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock
from urllib.parse import urlparse
from uuid import uuid4

import pytest
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.db.model_registry import configure_models
from src.modules.identity.domain.enums import WorkspaceMemberRole
from src.modules.invites.helpers.token import generate_token, hash_token
from src.modules.invites.models.invite_model import Invite
from src.modules.invites.schemas.invite_schemas import (
    InviteAcceptData,
    InviteAcceptExistingData,
    InviteCreateData,
)
from src.modules.invites.services import invite_service
from src.modules.users.models.user import User
from src.modules.workspaces.models.workspace import Workspace, WorkspaceMember


@asynccontextmanager
async def isolated_invite(monkeypatch, state):
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Use scripts/run_integration_tests.py para o banco isolado.")
    parsed = urlparse(url)
    if (
        parsed.scheme != "postgresql+asyncpg"
        or not parsed.hostname
        or parsed.path != "/aquariushub_test"
        or parsed.query
        or parsed.fragment
    ):
        pytest.fail("TEST_DATABASE_URL deve apontar para aquariushub_test.")

    configure_models()
    engine = create_async_engine(url)
    try:
        async with engine.connect() as connection:
            transaction = await connection.begin()
            try:
                sessions = async_sessionmaker(
                    bind=connection,
                    expire_on_commit=False,
                    autoflush=False,
                    join_transaction_mode="create_savepoint",
                )
                monkeypatch.setattr(invite_service, "AsyncSessionLocal", sessions)
                marker = uuid4().hex
                token = generate_token()
                now = datetime.now(UTC)
                data = InviteAcceptData(
                    token=token["token"],
                    username=f"invitee-{marker}",
                    password="synthetic-password",
                )
                async with sessions.begin() as db:
                    owner = User(
                        username=f"owner-{marker}",
                        email=f"owner-{marker}@example.com",
                        password_hash="test-only",
                    )
                    db.add(owner)
                    await db.flush()
                    workspace = Workspace(name="Test workspace", user_id=owner.id)
                    db.add(workspace)
                    await db.flush()
                    invite = Invite(
                        email=f"invitee-{marker}@example.com",
                        workspace_id=workspace.id,
                        issued_by_id=owner.id,
                        token_hash=token["token_hash"],
                        role=WorkspaceMemberRole.READER,
                        expires_at=now + timedelta(minutes=5),
                        used_at=now if state == "used" else None,
                        revoked_at=now if state == "revoked" else None,
                    )
                    if state == "expired":
                        invite.expires_at = now - timedelta(seconds=1)
                    if state == "existing_email":
                        db.add(
                            User(
                                username=f"existing-{marker}",
                                email=invite.email,
                                password_hash="test-only",
                            )
                        )
                    if state == "existing_username":
                        db.add(
                            User(
                                username=data.username,
                                email=f"existing-{marker}@example.com",
                                password_hash="test-only",
                            )
                        )
                    db.add(invite)
                    await db.flush()
                yield sessions, invite, data
            finally:
                await transaction.rollback()
    finally:
        await engine.dispose()


def test_accept_persists_account_membership_and_rejects_replay(monkeypatch):
    async def scenario():
        async with isolated_invite(monkeypatch, "valid") as (sessions, invite, data):
            response = await invite_service.accept_invite_and_create_account(data)
            async with sessions() as db:
                stored = await db.get(Invite, invite.id)
                member = await db.scalar(
                    select(WorkspaceMember).where(
                        WorkspaceMember.workspace_id == invite.workspace_id,
                        WorkspaceMember.user_id == response.accepted_by_id,
                    )
                )
                assert stored is not None and stored.used_at is not None
                assert stored.accepted_by_id == response.accepted_by_id
                assert member is not None and member.role == invite.role
                assert await db.get(User, response.accepted_by_id) is not None
            with pytest.raises(HTTPException) as error:
                await invite_service.accept_invite_and_create_account(data)
            assert error.value.status_code == 400

    asyncio.run(scenario())


def test_resend_revokes_only_active_invites_for_recipient_and_workspace(monkeypatch):
    async def scenario():
        async with isolated_invite(monkeypatch, "valid") as (sessions, original, _):
            now = datetime.now(UTC)
            async with sessions.begin() as db:
                other_workspace = Workspace(
                    name="Other workspace", user_id=original.issued_by_id
                )
                db.add(other_workspace)
                await db.flush()
                history = []
                for email, workspace_id, expires_at, used_at, revoked_at in [
                    (
                        original.email,
                        original.workspace_id,
                        now - timedelta(days=1),
                        None,
                        None,
                    ),
                    (
                        original.email,
                        original.workspace_id,
                        now + timedelta(days=1),
                        now,
                        None,
                    ),
                    (
                        original.email,
                        original.workspace_id,
                        now + timedelta(days=1),
                        None,
                        now,
                    ),
                    (
                        original.email,
                        other_workspace.id,
                        now + timedelta(days=1),
                        None,
                        None,
                    ),
                    (
                        f"other-{uuid4().hex}@example.com",
                        original.workspace_id,
                        now + timedelta(days=1),
                        None,
                        None,
                    ),
                ]:
                    item = Invite(
                        email=email,
                        workspace_id=workspace_id,
                        issued_by_id=original.issued_by_id,
                        token_hash=generate_token()["token_hash"],
                        role=WorkspaceMemberRole.READER,
                        expires_at=expires_at,
                        used_at=used_at,
                        revoked_at=revoked_at,
                    )
                    db.add(item)
                    history.append(item)
                await db.flush()
                original_states = {item.id: item.revoked_at for item in history}

            send = AsyncMock()
            monkeypatch.setattr(invite_service, "send_invite_email", send)
            admin = User(id=original.issued_by_id, general_admin=True)
            request = InviteCreateData(
                email=original.email,
                workspace_id=original.workspace_id,
                role=WorkspaceMemberRole.READER,
            )
            before = datetime.now(UTC)
            response = await invite_service.issue_invite(request, admin)
            after = datetime.now(UTC)
            send.assert_awaited_once()
            token = send.await_args.args[0]
            async with sessions() as db:
                stored_original = await db.get(Invite, original.id)
                assert (
                    stored_original is not None
                    and stored_original.revoked_at is not None
                )
                for item_id, revoked_at in original_states.items():
                    stored = await db.get(Invite, item_id)
                    assert stored is not None and stored.revoked_at == revoked_at
                new_invite = await db.scalar(
                    select(Invite).where(Invite.token_hash == hash_token(token))
                )
                assert new_invite is not None and new_invite.id != original.id
                assert new_invite.revoked_at is None and new_invite.used_at is None
                assert (
                    before + timedelta(days=1)
                    <= new_invite.expires_at
                    <= after + timedelta(days=1)
                )
                assert response.expires_at == new_invite.expires_at

    asyncio.run(scenario())


@pytest.mark.parametrize(
    ("state", "status_code"),
    [
        ("expired", 400),
        ("used", 400),
        ("revoked", 400),
        ("existing_email", 409),
        ("existing_username", 409),
    ],
)
def test_rejected_invite_leaves_no_membership(monkeypatch, state, status_code):
    async def scenario():
        async with isolated_invite(monkeypatch, state) as (sessions, invite, data):
            with pytest.raises(HTTPException) as error:
                await invite_service.accept_invite_and_create_account(data)
            assert error.value.status_code == status_code
            async with sessions() as db:
                assert (
                    await db.scalar(
                        select(WorkspaceMember.id).where(
                            WorkspaceMember.workspace_id == invite.workspace_id
                        )
                    )
                    is None
                )
                stored = await db.get(Invite, invite.id)
                assert stored is not None and stored.accepted_by_id is None

    asyncio.run(scenario())


@pytest.mark.parametrize(
    "membership_state", ["none", "same_workspace", "other_workspace"]
)
def test_existing_user_acceptance_checks_target_workspace(
    monkeypatch, membership_state
):
    async def scenario():
        async with isolated_invite(monkeypatch, "valid") as (sessions, invite, data):
            async with sessions.begin() as db:
                user = User(
                    username=data.username,
                    email=invite.email,
                    password_hash="test-only",
                )
                db.add(user)
                await db.flush()
                if membership_state != "none":
                    workspace_id = invite.workspace_id
                    if membership_state == "other_workspace":
                        workspace = Workspace(
                            name="Other workspace", user_id=invite.issued_by_id
                        )
                        db.add(workspace)
                        await db.flush()
                        workspace_id = workspace.id
                    db.add(
                        WorkspaceMember(
                            user_id=user.id,
                            workspace_id=workspace_id,
                            role=WorkspaceMemberRole.READER,
                            active=True,
                        )
                    )

            request = InviteAcceptExistingData(token=data.token)
            if membership_state == "same_workspace":
                with pytest.raises(HTTPException) as error:
                    await invite_service.accept_invite_for_existing_user(request, user)
                assert error.value.status_code == 409
            else:
                response = await invite_service.accept_invite_for_existing_user(
                    request, user
                )
                assert response.accepted_by_id == user.id

            async with sessions() as db:
                members = (
                    await db.scalars(
                        select(WorkspaceMember).where(
                            WorkspaceMember.user_id == user.id,
                            WorkspaceMember.workspace_id == invite.workspace_id,
                        )
                    )
                ).all()
                stored = await db.get(Invite, invite.id)
                assert len(members) == 1
                assert stored is not None
                if membership_state == "same_workspace":
                    assert stored.used_at is None
                    assert stored.accepted_by_id is None
                else:
                    assert stored.used_at is not None
                    assert stored.accepted_by_id == user.id

    asyncio.run(scenario())


@pytest.mark.parametrize("existing_account", [False, True])
def test_unknown_token_is_rejected_without_changes(monkeypatch, existing_account):
    async def scenario():
        async with isolated_invite(monkeypatch, "valid") as (sessions, invite, data):
            invalid_token = generate_token()["token"]
            if existing_account:
                async with sessions.begin() as db:
                    user = User(
                        username=data.username,
                        email=invite.email,
                        password_hash="test-only",
                    )
                    db.add(user)
                    await db.flush()
                accept = invite_service.accept_invite_for_existing_user(
                    InviteAcceptExistingData(token=invalid_token), user
                )
            else:
                accept = invite_service.accept_invite_and_create_account(
                    data.model_copy(update={"token": invalid_token})
                )

            with pytest.raises(HTTPException) as error:
                await accept
            assert error.value.status_code == 404
            async with sessions() as db:
                stored = await db.get(Invite, invite.id)
                assert stored is not None and stored.used_at is None
                assert stored.accepted_by_id is None and stored.revoked_at is None
                assert (
                    await db.scalar(
                        select(WorkspaceMember.id).where(
                            WorkspaceMember.workspace_id == invite.workspace_id
                        )
                    )
                    is None
                )
                if not existing_account:
                    assert (
                        await db.scalar(
                            select(User.id).where(User.email == invite.email)
                        )
                        is None
                    )

    asyncio.run(scenario())


@pytest.mark.parametrize("case", ["admin", "non_admin", "missing"])
def test_administrative_revocation(monkeypatch, case):
    async def scenario():
        async with isolated_invite(monkeypatch, "valid") as (sessions, invite, data):
            actor = User(id=invite.issued_by_id, general_admin=case != "non_admin")
            invite_id = uuid4() if case == "missing" else invite.id
            if case == "admin":
                assert await invite_service.revoke_invite(invite_id, actor) is None
                with pytest.raises(HTTPException) as error:
                    await invite_service.accept_invite_and_create_account(data)
                assert error.value.status_code == 400
            else:
                with pytest.raises(HTTPException) as error:
                    await invite_service.revoke_invite(invite_id, actor)
                assert error.value.status_code == (403 if case == "non_admin" else 404)

            async with sessions() as db:
                stored = await db.get(Invite, invite.id)
                assert stored is not None
                assert (stored.revoked_at is not None) == (case == "admin")
                assert stored.used_at is None and stored.accepted_by_id is None

    asyncio.run(scenario())
