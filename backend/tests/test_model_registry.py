from typing import cast

from sqlalchemy import Table, inspect
from sqlalchemy.dialects import postgresql
from sqlalchemy.schema import CreateIndex

from src.db.base import Base
from src.db.model_registry import User, Workspace, WorkspaceMember, configure_models


def test_configure_models_resolves_user_and_workspace_relationships():
    configure_models()

    assert inspect(User).relationships["memberships"].mapper.class_ is WorkspaceMember
    assert (
        inspect(Workspace).relationships["memberships"].mapper.class_ is WorkspaceMember
    )
    assert inspect(WorkspaceMember).relationships["user"].mapper.class_ is User
    assert {"users", "workspaces", "workspace_member", "jobs"} <= set(
        Base.metadata.tables
    )


def test_general_admin_index_is_unique_and_partial():
    index = next(
        i
        for i in cast(Table, User.__table__).indexes
        if i.name == "uq_single_general_admin"
    )
    sql = str(CreateIndex(index).compile(dialect=postgresql.dialect()))

    assert sql == (
        "CREATE UNIQUE INDEX uq_single_general_admin "
        "ON users (general_admin) WHERE general_admin IS TRUE"
    )
