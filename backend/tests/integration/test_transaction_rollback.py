import asyncio
import os
from urllib.parse import urlparse
from uuid import uuid4

import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError


def test_database_error_rolls_back_transaction() -> None:
    if not os.environ.get("TEST_DATABASE_URL"):
        pytest.skip("Use scripts/run_integration_tests.py para o banco isolado.")

    asyncio.run(_assert_transaction_is_rolled_back())


async def _assert_transaction_is_rolled_back() -> None:
    test_database_url = os.environ.get("TEST_DATABASE_URL")
    assert test_database_url is not None

    parsed_url = urlparse(test_database_url)
    if (
        parsed_url.scheme != "postgresql+asyncpg"
        or not parsed_url.hostname
        or parsed_url.path.lstrip("/") != "aquariushub_test"
    ):
        pytest.fail("TEST_DATABASE_URL deve apontar para o banco aquariushub_test.")

    os.environ["DATABASE_URL"] = test_database_url

    from src.db.session import AsyncSessionLocal
    from src.modules.users.models.user import User
    from src.modules.workspaces.models.workspace import WorkspaceMember

    user_id = uuid4()
    marker = user_id.hex

    with pytest.raises(DBAPIError):
        async with AsyncSessionLocal() as session, session.begin():
            session.add(
                User(
                    id=user_id,
                    email=f"{marker}@integration.test",
                    username=f"integration-{marker}",
                    password_hash="test-only",
                )
            )
            await session.flush()
            await session.execute(text("SELECT 1 / 0"))

    async with AsyncSessionLocal() as session:
        persisted_user = await session.get(User, user_id)
        assert persisted_user is None
        assert await session.scalar(text("SELECT 1")) == 1

    # Importing WorkspaceMember resolves User's bidirectional mapper relation.
    assert WorkspaceMember.__tablename__ == "workspace_member"
