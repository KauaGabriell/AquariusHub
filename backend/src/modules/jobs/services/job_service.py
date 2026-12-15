from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession

from src.modules.jobs.models import Job


async def create_job(
    session: AsyncSession, job_type: str, scheduled_in: datetime, dedup_key: str
) -> Job:
    job = Job(type=job_type, scheduled_in=scheduled_in, dedup_key=dedup_key)

    session.add(job)
    await session.flush()
    return job
