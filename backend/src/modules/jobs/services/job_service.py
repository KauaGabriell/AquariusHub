from datetime import UTC, datetime

from sqlalchemy import and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.jobs.models import Job


async def create_job(
    session: AsyncSession, job_type: str, scheduled_in: datetime, dedup_key: str
) -> Job:
    job = Job(type=job_type, scheduled_in=scheduled_in, dedup_key=dedup_key)

    session.add(job)
    await session.flush()
    return job


async def get_pending_and_failed_jobs(session: AsyncSession):
    now = datetime.now(UTC)
    result = await session.execute(
        select(Job).where(
            or_(
                and_(Job.state == "pending", Job.scheduled_in < now),
                Job.state == "failed",
            )
        )
    )
    jobs = result.scalars().all()
    return jobs
