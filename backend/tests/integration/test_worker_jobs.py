import asyncio
import os
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from urllib.parse import urlparse
from uuid import uuid4

import pytest
from sqlalchemy import delete, func, select, update
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.modules.jobs.domain.enums import StateJob
from src.modules.jobs.models import Job
from src.modules.jobs.services.job_service import get_pending_and_failed_jobs
from src.worker import claim_next_job, finalize_job


@asynccontextmanager
async def isolated_job():
    url = os.environ.get("TEST_DATABASE_URL")
    if not url:
        pytest.skip("Use scripts/run_integration_tests.py para o banco isolado.")
    parsed = urlparse(url)
    if (
        parsed.scheme != "postgresql+asyncpg"
        or not parsed.hostname
        or parsed.path != "/aquariushub_test"
    ):
        pytest.fail("TEST_DATABASE_URL deve apontar para aquariushub_test.")

    engine = create_async_engine(url)
    sessions = async_sessionmaker(engine, expire_on_commit=False)
    job_id = uuid4()
    inserted = False
    try:
        async with sessions() as db:
            # The worker claims any due job, so this test needs an empty queue.
            if await db.scalar(select(func.count()).select_from(Job)):
                pytest.skip("A tabela jobs do banco de teste precisa estar vazia.")
            db.add(
                Job(
                    id=job_id,
                    type="integration-test",
                    scheduled_in=datetime.now(UTC) - timedelta(minutes=1),
                    dedup_key=f"integration-{job_id}",
                )
            )
            await db.commit()
            inserted = True
        yield sessions, job_id
    finally:
        try:
            if inserted:
                async with sessions() as db:
                    await db.execute(delete(Job).where(Job.id == job_id))
                    await db.commit()
        finally:
            await engine.dispose()


def test_only_one_worker_claims_a_due_job():
    async def scenario():
        async with isolated_job() as (sessions, job_id):

            async def claim():
                async with sessions() as db:
                    return await claim_next_job(db)

            claims = await asyncio.gather(claim(), claim())
            claimed = [job for job in claims if job is not None]
            assert len(claimed) == 1
            assert claimed[0].id == job_id
            assert claimed[0].claim_token is not None
            assert claimed[0].attempts == 1

    asyncio.run(scenario())


def test_expired_lease_is_recovered_and_old_owner_cannot_finish():
    async def scenario():
        async with isolated_job() as (sessions, job_id):
            async with sessions() as db:
                first = await claim_next_job(db)
                assert first is not None
                old_token = first.claim_token
                assert old_token is not None
                await db.execute(
                    update(Job)
                    .where(Job.id == job_id)
                    .values(lease_expires_at=datetime.now(UTC) - timedelta(seconds=1))
                )
                await db.commit()

            async with sessions() as db:
                recovered = await claim_next_job(db)
                assert recovered is not None
                new_token = recovered.claim_token
                assert new_token is not None and new_token != old_token
                assert recovered.attempts == 2

            async with sessions() as db:
                assert not await finalize_job(db, job_id, old_token, StateJob.COMPLETED)
                assert await finalize_job(db, job_id, new_token, StateJob.COMPLETED)

    asyncio.run(scenario())


@pytest.mark.parametrize(
    "state", [StateJob.COMPLETED, StateJob.PENDING, StateJob.FAILED]
)
def test_expired_lease_cannot_finalize_even_with_matching_token(state):
    async def scenario():
        async with isolated_job() as (sessions, job_id):
            async with sessions() as db:
                job = await claim_next_job(db)
                assert job is not None and job.claim_token is not None
                token = job.claim_token
                await db.execute(
                    update(Job)
                    .where(Job.id == job_id)
                    .values(lease_expires_at=datetime.now(UTC) - timedelta(minutes=1))
                )
                await db.commit()

            async with sessions() as db:
                assert not await finalize_job(db, job_id, token, state)
                job = await db.get(Job, job_id)
                assert job is not None
                assert job.state == StateJob.PROCESSING
                assert job.claim_token == token

    asyncio.run(scenario())


def test_expired_job_fails_after_max_attempts():
    async def scenario():
        async with isolated_job() as (sessions, job_id):
            async with sessions() as db:
                await db.execute(
                    update(Job)
                    .where(Job.id == job_id)
                    .values(
                        state=StateJob.PROCESSING,
                        attempts=3,
                        claim_token=uuid4(),
                        lease_expires_at=datetime.now(UTC) - timedelta(seconds=1),
                    )
                )
                await db.commit()

            async with sessions() as db:
                assert await claim_next_job(db) is None
                job = await db.get(Job, job_id)
                assert job is not None
                assert job.state == StateJob.FAILED
                assert job.attempts == 3
                assert job.claim_token is None
                assert job.lease_expires_at is None

    asyncio.run(scenario())


def test_retry_waits_until_scheduled_time():
    async def scenario():
        async with isolated_job() as (sessions, job_id):
            async with sessions() as db:
                job = await claim_next_job(db)
                assert job is not None and job.claim_token is not None
                retry_at = datetime.now(UTC) + timedelta(minutes=5)
                assert await finalize_job(
                    db, job_id, job.claim_token, StateJob.PENDING, retry_at
                )

            async with sessions() as db:
                assert await claim_next_job(db) is None
                await db.execute(
                    update(Job)
                    .where(Job.id == job_id)
                    .values(scheduled_in=datetime.now(UTC) - timedelta(seconds=1))
                )
                await db.commit()
                retried = await claim_next_job(db)
                assert retried is not None
                assert retried.attempts == 2
                assert retried.state == StateJob.PROCESSING

    asyncio.run(scenario())


def test_operational_query_returns_only_overdue_pending_and_failed():
    async def scenario():
        async with isolated_job() as (sessions, overdue_id):
            now = datetime.now(UTC)
            failed_id, future_id, completed_id = uuid4(), uuid4(), uuid4()
            extra_ids = [failed_id, future_id, completed_id]
            try:
                async with sessions() as db:
                    for job_id, state, scheduled_in in (
                        (failed_id, StateJob.FAILED, now + timedelta(days=1)),
                        (future_id, StateJob.PENDING, now + timedelta(days=1)),
                        (completed_id, StateJob.COMPLETED, now - timedelta(days=1)),
                    ):
                        db.add(
                            Job(
                                id=job_id,
                                type="integration-test",
                                state=state,
                                scheduled_in=scheduled_in,
                                dedup_key=f"integration-{job_id}",
                            )
                        )
                    await db.commit()

                async with sessions() as db:
                    jobs = await get_pending_and_failed_jobs(db)
                    assert {job.id for job in jobs} == {overdue_id, failed_id}
            finally:
                async with sessions() as db:
                    await db.execute(delete(Job).where(Job.id.in_(extra_ids)))
                    await db.commit()

    asyncio.run(scenario())
