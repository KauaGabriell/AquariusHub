import asyncio
import os
from contextlib import asynccontextmanager
from urllib.parse import urlparse
from uuid import uuid4

import pytest
from sqlalchemy import delete, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.db.model_registry import configure_models
from src.modules.users.models.user import User
from src.modules.users.repository.user_repository import (
    GeneralAdminAlreadyExistsError,
)
from src.modules.users.schemas.user import GeneralAdminData
from src.modules.users.services import user_service


@asynccontextmanager
async def isolated_bootstrap(monkeypatch):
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
    sessions = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
    accounts = [
        GeneralAdminData(
            username=f"test-{marker}",
            email=f"{marker}@example.com",
            password="test-only-password",
        )
        for marker in (uuid4().hex for _ in range(4))
    ]
    ready = False
    try:
        async with sessions() as db:
            if await db.scalar(select(User.id).where(User.general_admin.is_(True))):
                pytest.skip("O banco de teste já possui administrador geral.")
        ready = True
        monkeypatch.setattr(user_service, "AsyncSessionLocal", sessions)
        yield sessions, accounts
    finally:
        try:
            if ready:
                async with sessions.begin() as db:
                    await db.execute(
                        delete(User).where(
                            User.username.in_(
                                [account.username for account in accounts]
                            )
                        )
                    )
        finally:
            await engine.dispose()


def make_user(account: GeneralAdminData, *, general_admin: bool) -> User:
    return User(
        username=account.username,
        email=account.email,
        password_hash="test-only",
        general_admin=general_admin,
    )


def test_bootstrap_creates_first_general_admin(monkeypatch):
    async def scenario():
        async with isolated_bootstrap(monkeypatch) as (sessions, accounts):
            admin = await user_service.bootstrap_general_admin_service(accounts[0])
            async with sessions() as db:
                stored = await db.get(User, admin.id)
                assert stored is not None
                assert stored.general_admin
                assert stored.username == accounts[0].username
                assert stored.password_hash != accounts[0].password

    asyncio.run(scenario())


def test_bootstrap_rejects_second_general_admin(monkeypatch):
    async def scenario():
        async with isolated_bootstrap(monkeypatch) as (sessions, accounts):
            await user_service.bootstrap_general_admin_service(accounts[0])
            with pytest.raises(GeneralAdminAlreadyExistsError):
                await user_service.bootstrap_general_admin_service(accounts[1])
            async with sessions() as db:
                count = await db.scalar(
                    select(func.count())
                    .select_from(User)
                    .where(User.general_admin.is_(True))
                )
                assert count == 1
                assert (
                    await db.scalar(
                        select(User.id).where(User.username == accounts[1].username)
                    )
                    is None
                )

    asyncio.run(scenario())


def test_multiple_regular_users_are_allowed(monkeypatch):
    async def scenario():
        async with isolated_bootstrap(monkeypatch) as (sessions, accounts):
            await user_service.bootstrap_general_admin_service(accounts[0])
            async with sessions.begin() as db:
                db.add_all(
                    make_user(account, general_admin=False) for account in accounts[1:3]
                )
            async with sessions() as db:
                count = await db.scalar(
                    select(func.count())
                    .select_from(User)
                    .where(
                        User.username.in_(
                            [account.username for account in accounts[1:3]]
                        ),
                        User.general_admin.is_(False),
                    )
                )
                assert count == 2

    asyncio.run(scenario())


def test_unique_index_rejects_concurrent_general_admins(monkeypatch):
    async def scenario():
        async with isolated_bootstrap(monkeypatch) as (sessions, accounts):

            async def insert_admin(account):
                async with sessions() as db:
                    db.add(make_user(account, general_admin=True))
                    try:
                        await db.commit()
                    except IntegrityError as exc:
                        await db.rollback()
                        return str(exc.orig)
                return None

            results = await asyncio.gather(
                *(insert_admin(account) for account in accounts[:2])
            )
            assert results.count(None) == 1
            error = next(result for result in results if result is not None)
            assert "uq_single_general_admin" in error
            async with sessions() as db:
                count = await db.scalar(
                    select(func.count())
                    .select_from(User)
                    .where(User.general_admin.is_(True))
                )
                assert count == 1

    asyncio.run(scenario())
