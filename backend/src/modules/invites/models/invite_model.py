from datetime import datetime
from uuid import UUID, uuid4

from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy import Enum as SqlEnum
from sqlalchemy.dialects import postgresql
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base
from src.modules.identity.domain.enums import WorkspaceMemberRole


class Invite(Base):
    __tablename__ = "invites"

    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)

    email: Mapped[str] = mapped_column(String(255), nullable=False)

    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("workspaces.id"))
    issued_by_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    accepted_by_id: Mapped[UUID | None] = mapped_column(ForeignKey("users.id"))

    token_hash: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)

    role: Mapped[WorkspaceMemberRole] = mapped_column(
        SqlEnum(
            WorkspaceMemberRole,
            name="workspace_member_role",
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class InviteSection(Base):
    __tablename__ = "invite_sections"

    invite_id: Mapped[UUID] = mapped_column(
        ForeignKey("invites.id"),
        primary_key=True,
    )
    section: Mapped[str] = mapped_column(String(100), primary_key=True)
