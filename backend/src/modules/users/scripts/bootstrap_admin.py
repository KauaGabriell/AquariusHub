import asyncio
from getpass import getpass

from src.db.model_registry import configure_models
from src.modules.users.repository.user_repository import (
    GeneralAdminAlreadyExistsError,
)
from src.modules.users.schemas.user import GeneralAdminData
from src.modules.users.services.user_service import bootstrap_general_admin_service

username = input("Username: ")
email = input("E-mail: ")
password = getpass("Senha: ")


async def main():
    configure_models()
    try:
        general_admin_data = GeneralAdminData(
            email=email,
            password=password,
            username=username,
        )

        await bootstrap_general_admin_service(general_admin_data)

    except GeneralAdminAlreadyExistsError:
        GeneralAdminAlreadyExistsError("Admin já existe na aplicação")


if __name__ == "__main__":
    asyncio.run(main())
