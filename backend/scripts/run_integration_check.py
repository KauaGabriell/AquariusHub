from __future__ import annotations

import os
import socket
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from dotenv import dotenv_values

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = BACKEND_DIR.parent
TEST_DATABASE_NAME = "aquariushub_test"


def required_setting(name: str, values: dict[str, str | None]) -> str:
    value = os.environ.get(name) or values.get(name)
    if not value:
        raise SystemExit(f"Configure {name} no ambiente ou em .env da raiz.")
    return value


def find_available_port() -> int:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return int(listener.getsockname()[1])


def run_compose(
    repository_root: Path,
    project_name: str,
    environment: dict[str, str],
    *arguments: str,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            "docker",
            "compose",
            "--project-name",
            project_name,
            "--profile",
            "integration",
            *arguments,
            "postgres-test",
        ],
        cwd=repository_root,
        env=environment,
        check=False,
        text=True,
    )


def run_integration() -> int:
    root_values = dotenv_values(REPOSITORY_ROOT / ".env")
    environment = os.environ.copy()
    for name in (
        "POSTGRES_TEST_USER",
        "POSTGRES_TEST_PASSWORD",
        "POSTGRES_TEST_DATABASE",
    ):
        environment[name] = required_setting(name, root_values)
    if environment["POSTGRES_TEST_DATABASE"] != TEST_DATABASE_NAME:
        raise SystemExit(f"POSTGRES_TEST_DATABASE deve ser {TEST_DATABASE_NAME}.")

    port = find_available_port()
    environment["POSTGRES_TEST_HOST_PORT"] = str(port)
    username = quote(environment["POSTGRES_TEST_USER"], safe="")
    password = quote(environment["POSTGRES_TEST_PASSWORD"], safe="")
    environment["TEST_DATABASE_URL"] = (
        f"postgresql+asyncpg://{username}:{password}"
        f"@127.0.0.1:{port}/{environment['POSTGRES_TEST_DATABASE']}"
    )
    project_name = f"aquariushub-test-{uuid4().hex[:12]}"

    exit_code = 1
    try:
        start_result = run_compose(
            REPOSITORY_ROOT,
            project_name,
            environment,
            "up",
            "--detach",
            "--wait",
        )
        if start_result.returncode:
            exit_code = start_result.returncode
        else:
            exit_code = subprocess.run(
                [
                    "uv",
                    "run",
                    "--locked",
                    "--all-groups",
                    "python",
                    "scripts/run_integration_tests.py",
                ],
                cwd=BACKEND_DIR,
                env=environment,
                check=False,
            ).returncode
    finally:
        cleanup = run_compose(
            REPOSITORY_ROOT,
            project_name,
            environment,
            "down",
            "--volumes",
            "--remove-orphans",
        )
        if cleanup.returncode:
            print("Falha ao remover recursos do banco efêmero.", file=sys.stderr)
            if exit_code == 0:
                exit_code = cleanup.returncode

    return exit_code


if __name__ == "__main__":
    raise SystemExit(run_integration())
