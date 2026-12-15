from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import Enum as SqlEnum
from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base
from src.modules.identity.domain.enums import WorkspaceMemberRole

if TYPE_CHECKING:
    from src.modules.users.models.user import User


class Workspace(Base):
    __tablename__ = "workspaces"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    name: Mapped[str] = mapped_column(String(100), nullable=True)
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    memberships: Mapped[list["WorkspaceMember"]] = relationship(
        back_populates="workspace"
    )


class WorkspaceMember(Base):
    __tablename__ = "workspace_member"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    user_id: Mapped[UUID] = mapped_column(ForeignKey("users.id"))
    workspace_id: Mapped[UUID] = mapped_column(ForeignKey("workspaces.id"))
    role: Mapped[WorkspaceMemberRole] = mapped_column(
        SqlEnum(
            WorkspaceMemberRole,
            name="workspace_member_role",
            values_callable=lambda enum_cls: [item.value for item in enum_cls],
        ),
        default=WorkspaceMemberRole.READER,
        nullable=False,
    )
    active: Mapped[bool] = mapped_column(default=True)

    user: Mapped["User"] = relationship(back_populates="memberships")
    workspace: Mapped["Workspace"] = relationship(back_populates="memberships")
