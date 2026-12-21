from datetime import datetime
from html import escape
from urllib.parse import urlencode

import resend
from fastapi import HTTPException, status
from pydantic import EmailStr
from resend.exceptions import ResendError

from src.core.config import settings

resend.api_key = settings.RESEND_KEY

import asyncio
from uuid import UUID


async def send_with_retry(params: resend.Emails.SendParams, invite_id: UUID):
    options: resend.Emails.SendOptions = {"idempotency_key": f"invite/{invite_id}"}

    for attempt in range(2):
        try:
            return await resend.Emails.send_async(params, options)

        except ResendError as error:
            retryable = str(error.code) in {"429", "500", "502", "503", "504"}

            if attempt == 1 or not retryable:
                raise

            retry_after = next(
                (v for k, v in error.headers.items() if k.lower() == "retry-after"),
                "1",
            )

            if not retry_after.isdigit() or int(retry_after) > 2:
                raise

            await asyncio.sleep(int(retry_after))


async def send_invite_email(
    token: str,
    invite_email: EmailStr,
    workspace_name: str,
    expires_at: datetime,
    invite_id: UUID,
) -> None:
    if not settings.RESEND_INVITE_TEMPLATE_ID:
        raise RuntimeError("RESEND_INVITE_TEMPLATE_ID não configurado")

    accept_url = f"{settings.frontend_url.rstrip('/')}/accept-invite?{urlencode({'token': token})}"
    params: resend.Emails.SendParams = {
        "from": settings.FROM_EMAIL,
        "to": [str(invite_email)],
        "template": {
            "id": settings.RESEND_INVITE_TEMPLATE_ID,
            "variables": {
                "WORKSPACE_NAME": escape(workspace_name),
                "EXPIRES_AT": expires_at.strftime("%d/%m/%Y às %H:%M UTC"),
                "ACCEPT_URL": accept_url,
            },
        },
    }
    try:
        await send_with_retry(params, invite_id)
    except ResendError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Falha ao enviar o E-mail",
        )
