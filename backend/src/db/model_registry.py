from src.db.base import Base
from src.modules.jobs.models.job import Job
from src.modules.users.models.user import User
from src.modules.workspaces.models.workspace import Workspace, WorkspaceMember

__all__ = ["Job", "User", "Workspace", "WorkspaceMember", "configure_models"]


def configure_models() -> None:
    Base.registry.configure()
