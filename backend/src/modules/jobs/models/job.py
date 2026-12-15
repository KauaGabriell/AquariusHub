from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, String
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base
from src.modules.jobs.domain.enums import StateJob


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), nullable=False, primary_key=True, default=uuid4
    )
    type: Mapped[str] = mapped_column(String(120), nullable=False)
    state: Mapped[StateJob] = mapped_column(
        SqlEnum(
            StateJob,
            name="state_job",
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        default=StateJob.PENDING,
        nullable=False,
    )
    scheduled_in: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    attempts: Mapped[int] = mapped_column(nullable=False, default=0)
    dedup_key: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    lease_expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    claim_token: Mapped[UUID | None] = mapped_column(
        PG_UUID(as_uuid=True), nullable=True
    )
