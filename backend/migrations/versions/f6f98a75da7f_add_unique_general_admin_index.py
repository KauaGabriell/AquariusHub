"""add unique general admin index

Revision ID: f6f98a75da7f
Revises: ddc96e21815f
Create Date: 2026-12-18 01:28:57.637091

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f6f98a75da7f'
down_revision: Union[str, Sequence[str], None] = 'ddc96e21815f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_index(
        "uq_single_general_admin",
        "users",
        ["general_admin"],
        unique=True,
        postgresql_where=sa.text("general_admin IS TRUE"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index("uq_single_general_admin", table_name="users")
