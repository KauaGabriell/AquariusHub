from pathlib import Path
from typing import Any, cast

import pytest
from pydantic import ValidationError

from src.core.config import Settings


def test_frontend_url_is_loaded_from_env_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.delenv("FRONTEND_URL", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("FRONTEND_URL=http://localhost:5173\n", encoding="utf-8")

    settings = cast(Any, Settings)(_env_file=env_file)

    assert settings.frontend_url == "http://localhost:5173"


def test_frontend_url_is_required(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("FRONTEND_URL", raising=False)

    with pytest.raises(ValidationError):
        cast(Any, Settings)(_env_file=None)
