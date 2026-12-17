import asyncio
import logging
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

from sqlalchemy import CursorResult, and_, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.session import AsyncSessionLocal
from src.modules.jobs.domain.enums import StateJob
from src.modules.jobs.models import Job


class JobOwnershipLostError(Exception):
    pass


logger = logging.getLogger(__name__)


def clear_job_claim(job: Job):
    job.lease_expires_at = None
    job.claim_token = None


async def claim_next_job(db: AsyncSession):
    now = datetime.now(UTC)
    expires_at = now + timedelta(minutes=2)
    expired = Job.lease_expires_at <= now
    result = await db.execute(
        select(Job)
        .where(
            or_(
                and_(Job.state == "pending", Job.scheduled_in <= now),
                and_(Job.state == "processing", expired),
            )
        )
        .with_for_update(skip_locked=True)
        .limit(1)
    )

    job = result.scalar_one_or_none()
    if job is None:
        return

    if job.attempts >= 3:
        job.state = StateJob.FAILED
        clear_job_claim(job)
        await db.commit()
        return

    job.state = StateJob.PROCESSING
    job.attempts += 1
    job.lease_expires_at = expires_at
    job.claim_token = uuid4()

    await db.commit()
    return job


async def run_worker(handlers: dict):
    while True:
        try:
            async with AsyncSessionLocal() as db:
                job = await claim_next_job(db)

            if job is not None:
                job_id, claim_token, attempts = job.id, job.claim_token, job.attempts
                if claim_token is None:
                    raise RuntimeError("Job reivindicado sem claim_token")

                scheduled_in = None
                try:
                    await execute_job_with_heartbeat(handlers=handlers, job=job)
                except JobOwnershipLostError:
                    logger.warning("Posse do job %s perdida", job.id)
                    continue
                except Exception:
                    logger.exception("Falha ao executar o job %s", job_id)
                    if attempts < 3:
                        state = StateJob.PENDING
                        scheduled_in = datetime.now(UTC) + timedelta(seconds=40)
                    else:
                        state = StateJob.FAILED
                else:
                    state = StateJob.COMPLETED

                async with AsyncSessionLocal() as db:
                    if not await finalize_job(
                        db, job_id, claim_token, state, scheduled_in
                    ):
                        logger.warning("Worker perdeu a posse do job %s", job_id)

        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception("Falha no worker")

        await asyncio.sleep(5)


async def dispatch_job(handlers: dict, job: Job):
    handler = handlers.get(job.type)

    if handler is None:
        raise ValueError("Handler não encontrado")

    await handler(job)


async def finalize_job(
    db: AsyncSession,
    job_id: UUID,
    claim_token: UUID,
    state: StateJob,
    scheduled_in: datetime | None = None,
) -> bool:
    values: dict[str, StateJob | datetime | None] = {
        "state": state,
        "lease_expires_at": None,
        "claim_token": None,
    }
    if scheduled_in is not None:
        values["scheduled_in"] = scheduled_in

    result = await db.execute(
        update(Job)
        .where(
            and_(
                Job.id == job_id,
                Job.claim_token == claim_token,
                Job.state == StateJob.PROCESSING,
                Job.lease_expires_at > func.clock_timestamp(),
            )
        )
        .values(**values)
        .execution_options(synchronize_session=False)
    )

    if not isinstance(result, CursorResult) or result.rowcount < 0:
        await db.rollback()
        raise RuntimeError("Não foi possível verificar a atualização do job")

    if result.rowcount == 0:
        await db.rollback()
        return False

    await db.commit()
    return True


async def renew_job_lease(db: AsyncSession, job_id: UUID, claim_token: UUID):
    now = datetime.now(UTC)
    new_lease = now + timedelta(minutes=2)

    update_result = await db.execute(
        update(Job)
        .where(
            and_(
                Job.id == job_id,
                Job.claim_token == claim_token,
                Job.state == "processing",
                Job.lease_expires_at > now,
            )
        )
        .values(lease_expires_at=new_lease)
    )

    if not isinstance(update_result, CursorResult) or update_result.rowcount < 0:
        await db.rollback()
        raise RuntimeError("Não foi possível verificar a atualização do job")

    if update_result.rowcount == 0:
        await db.rollback()
        return False

    await db.commit()
    return True


async def maintain_job_lease(job_id: UUID, claim_token: UUID):
    while True:
        await asyncio.sleep(30)
        async with AsyncSessionLocal() as db:
            renewed = await renew_job_lease(db, job_id, claim_token)

            if not renewed:
                return


async def execute_job_with_heartbeat(handlers: dict, job: Job):
    claim_token = job.claim_token

    if claim_token is None:
        raise RuntimeError("Job reivindicado sem claim_token")

    heartbeat_task = asyncio.create_task(
        maintain_job_lease(job_id=job.id, claim_token=claim_token)
    )
    job_task = asyncio.create_task(dispatch_job(handlers, job))
    try:
        done, _ = await asyncio.wait(
            [heartbeat_task, job_task], return_when=asyncio.FIRST_COMPLETED
        )

        if heartbeat_task in done:
            heartbeat_task.result()
            raise JobOwnershipLostError("Posse Perdida")

        if job_task in done:
            job_task.result()

    finally:
        heartbeat_task.cancel()
        job_task.cancel()
        await asyncio.gather(heartbeat_task, job_task, return_exceptions=True)
