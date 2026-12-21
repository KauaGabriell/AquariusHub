import asyncio
from datetime import UTC, datetime
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from resend.exceptions import ResendError

from src.core.config import settings
from src.modules.emails.emails import send_invite_email


def test_invite_uses_resend_template(monkeypatch: pytest.MonkeyPatch):
    send = AsyncMock(return_value={"id": "email-id"})
    invite_id = uuid4()
    monkeypatch.setattr("src.modules.emails.emails.resend.Emails.send_async", send)
    monkeypatch.setattr(settings, "RESEND_INVITE_TEMPLATE_ID", "template-id")
    monkeypatch.setattr(settings, "frontend_url", "https://example.com/")

    asyncio.run(
        send_invite_email(
            "token+/",
            "user@example.com",
            "Equipe & Projetos",
            datetime(2026, 12, 21, 12, 30, tzinfo=UTC),
            invite_id,
        )
    )

    call_args = send.await_args
    assert call_args is not None
    params = call_args.args[0]
    assert call_args.args[1] == {"idempotency_key": f"invite/{invite_id}"}
    assert params["to"] == ["user@example.com"]
    assert params["template"] == {
        "id": "template-id",
        "variables": {
            "WORKSPACE_NAME": "Equipe &amp; Projetos",
            "EXPIRES_AT": "21/12/2026 às 12:30 UTC",
            "ACCEPT_URL": "https://example.com/accept-invite?token=token%2B%2F",
        },
    }
    assert "html" not in params


def test_invite_requires_template_id(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(settings, "RESEND_INVITE_TEMPLATE_ID", "")
    with pytest.raises(RuntimeError, match="RESEND_INVITE_TEMPLATE_ID"):
        asyncio.run(
            send_invite_email(
                "token", "user@example.com", "Equipe", datetime.now(UTC), uuid4()
            )
        )


def test_invite_retries_temporary_failure(monkeypatch: pytest.MonkeyPatch):
    invite_id = uuid4()
    failure = ResendError(
        code=503,
        error_type="service_unavailable",
        message="Synthetic failure",
        suggested_action="Retry later",
        headers={"Retry-After": "1"},
    )
    send = AsyncMock(side_effect=[failure, {"id": "email-id"}])
    sleep = AsyncMock()
    monkeypatch.setattr("src.modules.emails.emails.resend.Emails.send_async", send)
    monkeypatch.setattr("src.modules.emails.emails.asyncio.sleep", sleep)
    monkeypatch.setattr(settings, "RESEND_INVITE_TEMPLATE_ID", "template-id")
    monkeypatch.setattr(settings, "frontend_url", "https://example.com/")

    asyncio.run(
        send_invite_email(
            "synthetic-token",
            "user@example.com",
            "Example Workspace",
            datetime(2026, 12, 21, 12, 30, tzinfo=UTC),
            invite_id,
        )
    )

    assert send.await_count == 2
    first, second = send.await_args_list
    assert first.args == second.args
    assert first.args[1] == {"idempotency_key": f"invite/{invite_id}"}
    sleep.assert_awaited_once_with(1)
