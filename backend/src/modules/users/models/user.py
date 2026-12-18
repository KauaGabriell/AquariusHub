from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from sqlalchemy import Index, String, Text, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base

if TYPE_CHECKING:
    from src.modules.workspaces.models.workspace import WorkspaceMember


class User(Base):
    __tablename__ = "users"

    id: Mapped[UUID] = mapped_column(
        PG_UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True, nullable=False
    )
    username: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    totp_secret_encrypted: Mapped[str | None] = mapped_column(Text, nullable=True)
    avatar_key: Mapped[str | None] = mapped_column(String(512), nullable=True)
    timezone: Mapped[str] = mapped_column(
        String(64), nullable=False, default="America/Sao_Paulo"
    )
    general_admin: Mapped[bool] = mapped_column(nullable=False, default=False)

    memberships: Mapped[list["WorkspaceMember"]] = relationship(back_populates="user")
    __table_args__ = (
        Index(
            "uq_single_general_admin",
            "general_admin",
            unique=True,
            postgresql_where=text("general_admin IS TRUE"),
        ),
    )
