from src.db.session import AsyncSessionLocal
from src.modules.users.repository.user_repository import (
    GeneralAdminData,
    bootstrap_general_admin,
)


async def bootstrap_general_admin_service(
    general_admin_data: GeneralAdminData,
):
    async with AsyncSessionLocal() as db:
        admin = await bootstrap_general_admin(general_admin_data, db)
        await db.commit()
    return admin
