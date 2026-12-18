import asyncio
from types import SimpleNamespace
from typing import cast
from unittest.mock import AsyncMock, patch
from uuid import uuid4

import pytest

from src import worker


def make_job():
    return cast(
        worker.Job, SimpleNamespace(id=uuid4(), claim_token=uuid4(), attempts=1)
    )


def test_run_with_heartbeat_completes_and_stops_heartbeat():
    async def scenario():
        stopped = asyncio.Event()

        async def heartbeat(job_id, claim_token):
            try:
                await asyncio.Event().wait()
            finally:
                stopped.set()

        handler = AsyncMock()
        with (
            patch.object(worker, "maintain_job_lease", heartbeat),
            patch.object(worker, "dispatch_job", handler),
        ):
            job = make_job()
            await worker.execute_job_with_heartbeat({}, job)

        handler.assert_awaited_once_with({}, job)
        assert stopped.is_set()

    asyncio.run(scenario())


def test_run_with_heartbeat_propagates_handler_failure():
    async def scenario():
        async def heartbeat(job_id, claim_token):
            await asyncio.Event().wait()

        handler = AsyncMock(side_effect=ValueError("handler failed"))
        with (
            patch.object(worker, "maintain_job_lease", heartbeat),
            patch.object(worker, "dispatch_job", handler),
            pytest.raises(ValueError, match="handler failed"),
        ):
            await worker.execute_job_with_heartbeat({}, make_job())

    asyncio.run(scenario())


@pytest.mark.parametrize("heartbeat_error", [False, True])
def test_run_with_heartbeat_stops_handler_when_heartbeat_ends(heartbeat_error):
    async def scenario():
        handler_started = asyncio.Event()
        handler_stopped = asyncio.Event()

        async def handler(handlers, job):
            handler_started.set()
            try:
                await asyncio.Event().wait()
            finally:
                handler_stopped.set()

        async def heartbeat(job_id, claim_token):
            await handler_started.wait()
            if heartbeat_error:
                raise ValueError("database failed")

        expected = ValueError if heartbeat_error else worker.JobOwnershipLostError
        with (
            patch.object(worker, "maintain_job_lease", heartbeat),
            patch.object(worker, "dispatch_job", handler),
            pytest.raises(expected),
        ):
            await worker.execute_job_with_heartbeat({}, make_job())

        assert handler_stopped.is_set()

    asyncio.run(scenario())


def test_run_with_heartbeat_requires_claim_token():
    job = make_job()
    job.claim_token = None
    with pytest.raises(RuntimeError, match="claim_token"):
        asyncio.run(worker.execute_job_with_heartbeat({}, job))


def test_worker_does_not_finish_job_after_ownership_loss():
    async def scenario():
        session = object()

        class SessionContext:
            async def __aenter__(self):
                return session

            async def __aexit__(self, exc_type, exc, traceback):
                return False

        finish = AsyncMock()
        with (
            patch.object(worker, "AsyncSessionLocal", return_value=SessionContext()),
            patch.object(
                worker,
                "execute_job_with_heartbeat",
                AsyncMock(side_effect=worker.JobOwnershipLostError()),
            ),
            patch.object(worker, "finalize_job", finish),
            patch.object(
                worker,
                "claim_next_job",
                AsyncMock(side_effect=[make_job(), asyncio.CancelledError()]),
            ),
            pytest.raises(asyncio.CancelledError),
        ):
            await worker.run_worker({})

        finish.assert_not_awaited()

    asyncio.run(scenario())
