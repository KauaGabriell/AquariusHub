from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

SRC_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    frontend_url: str
    database_url: str
    JWT_SECRET: str

    model_config = SettingsConfigDict(
        env_file=SRC_DIR / ".env",
        env_file_encoding="utf-8",
    )


settings = Settings()  # type: ignore
