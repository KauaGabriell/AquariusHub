import asyncio
import os
from types import SimpleNamespace
from unittest.mock import AsyncMock
from urllib.parse import urlparse
from uuid import uuid4

import pytest
from sqlalchemy import delete, select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.db.model_registry import configure_models
from src.modules.identity.domain.enums import WorkspaceMemberRole
from src.modules.invites.models.invite_model import Invite
from src.modules.invites.schemas.invite_schemas import InviteCreateData
from src.modules.invites.services import invite_service
from src.modules.users.models.user import User
from src.modules.workspaces.models.workspace import Workspace


def test_concurrent_invites_leave_one_active_invite(monkeypatch):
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

    async def scenario():
        configure_models()
        engine = create_async_engine(url)
        sessions = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
        owner_id, workspace_id = uuid4(), uuid4()
        email = f"invitee-{uuid4().hex}@example.com"
        tasks = []
        release = asyncio.Event()
        try:
            # Independent transactions need committed setup rows.
            async with sessions.begin() as db:
                db.add(
                    User(
                        id=owner_id,
                        username=f"owner-{owner_id.hex}",
                        email=f"owner-{owner_id.hex}@example.com",
                        password_hash="test-only",
                    )
                )
                await db.flush()
                db.add(
                    Workspace(id=workspace_id, name="Test workspace", user_id=owner_id)
                )

            monkeypatch.setattr(invite_service, "AsyncSessionLocal", sessions)
            send = AsyncMock()
            monkeypatch.setattr(invite_service, "send_invite_email", send)
            original_lookup = invite_service.list_active_invites
            original_workspace = invite_service.find_workspace_by_id
            first_lookup = asyncio.Event()
            second_attempt = asyncio.Event()
            lookup_count = 0
            workspace_count = 0
            second_pid = None

            async def controlled_workspace(workspace_id, db, *, for_update=False):
                nonlocal workspace_count, second_pid
                workspace_count += 1
                if workspace_count == 2:
                    second_pid = await db.scalar(text("SELECT pg_backend_pid()"))
                    second_attempt.set()
                return await original_workspace(workspace_id, db, for_update=for_update)

            async def controlled_lookup(workspace_id, invite_email, db):
                nonlocal lookup_count
                lookup_count += 1
                if lookup_count == 1:
                    first_lookup.set()
                    await release.wait()
                return await original_lookup(workspace_id, invite_email, db)

            monkeypatch.setattr(
                invite_service, "find_workspace_by_id", controlled_workspace
            )
            monkeypatch.setattr(
                invite_service, "list_active_invites", controlled_lookup
            )
            request = InviteCreateData(
                email=email, workspace_id=workspace_id, role=WorkspaceMemberRole.READER
            )
            admin = SimpleNamespace(id=owner_id, general_admin=True)
            tasks.append(
                asyncio.create_task(invite_service.issue_invite(request, admin))
            )
            await asyncio.wait_for(first_lookup.wait(), timeout=10)
            tasks.append(
                asyncio.create_task(invite_service.issue_invite(request, admin))
            )
            await asyncio.wait_for(second_attempt.wait(), timeout=10)

            async def wait_for_database_lock():
                async with sessions() as observer:
                    while not await observer.scalar(
                        text(
                            "SELECT cardinality(pg_blocking_pids(CAST(:pid AS integer)))"
                        ),
                        {"pid": second_pid},
                    ):
                        await asyncio.sleep(0.02)

            await asyncio.wait_for(wait_for_database_lock(), timeout=10)
            assert lookup_count == 1
            release.set()
            await asyncio.wait_for(asyncio.gather(*tasks), timeout=10)
            assert send.await_count == 2
            async with sessions() as db:
                invites = (
                    await db.scalars(
                        select(Invite).where(Invite.workspace_id == workspace_id)
                    )
                ).all()
                assert len(invites) == 2
                assert sum(item.revoked_at is None for item in invites) == 1
        finally:
            release.set()
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            try:
                async with sessions.begin() as db:
                    await db.execute(
                        delete(Invite).where(Invite.workspace_id == workspace_id)
                    )
                    await db.execute(
                        delete(Workspace).where(Workspace.id == workspace_id)
                    )
                    await db.execute(delete(User).where(User.id == owner_id))
            finally:
                await engine.dispose()

    asyncio.run(scenario())
