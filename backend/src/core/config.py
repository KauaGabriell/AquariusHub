from pathlib import Path

from pydantic import EmailStr
from pydantic_settings import BaseSettings, SettingsConfigDict

SRC_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    frontend_url: str
    database_url: str
    JWT_SECRET: str
    RESEND_KEY: str
    FROM_EMAIL: EmailStr
    RESEND_INVITE_TEMPLATE_ID: str = ""

    model_config = SettingsConfigDict(
        env_file=SRC_DIR / ".env",
        env_file_encoding="utf-8",
    )


settings = Settings()  # type: ignore
