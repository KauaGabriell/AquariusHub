from pathlib import Path
from typing import Any, cast

import pytest
from pydantic import ValidationError

from src.core.config import Settings

DATABASE_URL = "postgresql+asyncpg://test_user:test_password@localhost/test_db"
OTHER_SETTINGS = (
    "JWT_SECRET=test-secret\nRESEND_KEY=test-key\nFROM_EMAIL=test@example.com\n"
)


def test_frontend_url_is_loaded_from_env_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.delenv("FRONTEND_URL", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        f"FRONTEND_URL=http://localhost:5173\nDATABASE_URL={DATABASE_URL}\n{OTHER_SETTINGS}",
        encoding="utf-8",
    )

    settings = cast(Any, Settings)(_env_file=env_file)

    assert settings.frontend_url == "http://localhost:5173"


def test_database_url_is_loaded_from_env_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.delenv("DATABASE_URL", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        f"FRONTEND_URL=http://localhost:5173\nDATABASE_URL={DATABASE_URL}\n{OTHER_SETTINGS}",
        encoding="utf-8",
    )

    settings = cast(Any, Settings)(_env_file=env_file)

    assert settings.database_url == DATABASE_URL


def test_frontend_url_is_required(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("FRONTEND_URL", raising=False)
    monkeypatch.setenv("DATABASE_URL", DATABASE_URL)

    with pytest.raises(ValidationError):
        cast(Any, Settings)(_env_file=None)


def test_database_url_is_required(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("FRONTEND_URL", "http://localhost:5173")
    monkeypatch.delenv("DATABASE_URL", raising=False)

    with pytest.raises(ValidationError) as error:
        cast(Any, Settings)(_env_file=None)

    assert any(item["loc"] == ("database_url",) for item in error.value.errors())
