"""Publish the AquariusHub invite template and save its ID in src/.env."""

import json
import os
from getpass import getpass
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import set_key

BACKEND_DIR = Path(__file__).resolve().parents[1]
ENV_FILE = BACKEND_DIR / "src" / ".env"
HTML_FILE = BACKEND_DIR / "src" / "modules" / "emails" / "invite.html"
ALIAS = "aquariushub-workspace-invite"


def request_resend(path: str, api_key: str, payload: dict | None = None) -> dict:
    request = Request(
        f"https://api.resend.com{path}",
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST" if payload is not None else "GET",
    )
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def main() -> None:
    if not ENV_FILE.is_file():
        raise SystemExit("Crie backend/src/.env antes de publicar.")

    api_key = os.environ.get("RESEND_MANAGEMENT_KEY") or getpass(
        "Resend full access key: "
    )
    if not api_key:
        raise SystemExit("Chave de gerenciamento ausente.")

    try:
        existing = request_resend(f"/templates/{ALIAS}", api_key)
    except HTTPError as error:
        if error.code != 404:
            raise SystemExit(
                f"Consulta ao Resend falhou (HTTP {error.code})."
            ) from error
    except URLError as error:
        raise SystemExit("Falha de conexão com o Resend.") from error
    else:
        raise SystemExit(f"Template já existe: {existing['id']}. Revise-o no Resend.")

    payload = {
        "name": "AquariusHub - Convite de workspace",
        "alias": ALIAS,
        "subject": "Você foi convidado para o AquariusHub!",
        "html": HTML_FILE.read_text(encoding="utf-8"),
        "variables": [
            {"key": key, "type": "string"}
            for key in ("WORKSPACE_NAME", "EXPIRES_AT", "ACCEPT_URL")
        ],
    }
    try:
        template_id = request_resend("/templates", api_key, payload)["id"]
        print(f"Template criado: {template_id}")
        request_resend(f"/templates/{template_id}/publish", api_key, {})
    except HTTPError as error:
        raise SystemExit(
            f"Criação ou publicação falhou (HTTP {error.code})."
        ) from error
    except URLError as error:
        raise SystemExit(
            "Falha de conexão. Confira o estado no Resend antes de repetir."
        ) from error

    set_key(str(ENV_FILE), "RESEND_INVITE_TEMPLATE_ID", template_id, quote_mode="never")
    print("Template publicado. ID salvo em backend/src/.env.")


if __name__ == "__main__":
    main()
