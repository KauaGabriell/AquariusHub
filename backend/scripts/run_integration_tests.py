from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlparse

from dotenv import dotenv_values

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = BACKEND_DIR.parent
TEST_DATABASE_NAME = "aquariushub_test"


def load_test_database_url() -> str:
    """Load only the explicit test URL; never fall back to the dev DB URL."""
    root_env = dotenv_values(REPOSITORY_ROOT / ".env")
    database_url = os.environ.get("TEST_DATABASE_URL") or root_env.get(
        "TEST_DATABASE_URL"
    )
    if not database_url:
        raise SystemExit("Configure TEST_DATABASE_URL no .env da raiz ou no ambiente.")

    parsed_url = urlparse(database_url)
    if parsed_url.scheme != "postgresql+asyncpg":
        raise SystemExit("TEST_DATABASE_URL deve usar postgresql+asyncpg.")
    if not parsed_url.hostname:
        raise SystemExit("TEST_DATABASE_URL deve informar um host.")
    if parsed_url.path.lstrip("/") != TEST_DATABASE_NAME:
        raise SystemExit(f"TEST_DATABASE_URL deve apontar para {TEST_DATABASE_NAME}.")

    return database_url


def run(command: list[str], environment: dict[str, str]) -> None:
    result = subprocess.run(command, cwd=BACKEND_DIR, env=environment, check=False)
    if command[-1:] == ["tests/integration"] and result.returncode == 5:
        raise SystemExit("Nenhum teste de integração foi encontrado.")
    if result.returncode:
        print(
            f"Comando falhou ({result.returncode}): {' '.join(command)}",
            file=sys.stderr,
        )
        raise SystemExit(result.returncode)


def main() -> None:
    environment = os.environ.copy()
    environment["TEST_DATABASE_URL"] = load_test_database_url()
    environment["DATABASE_URL"] = environment["TEST_DATABASE_URL"]
    environment.setdefault("FRONTEND_URL", "http://localhost:5173")

    run([sys.executable, "-m", "alembic", "upgrade", "head"], environment)
    run(
        [sys.executable, "-m", "pytest", "-q", "tests/integration"],
        environment,
    )


if __name__ == "__main__":
    main()
