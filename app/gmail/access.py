"""Gmail access while the Google app is in testing mode.

Google only lets listed test users authorize an app in testing, so FlowJob asks everyone else to request access
first. A request is stored (one per user) and emailed to the team, who add the address as a Google test user and
then approve the request. Without SMTP settings the request is still stored and logged.
"""
from __future__ import annotations

import asyncio
import logging
import smtplib
from datetime import UTC, datetime, timedelta
from email.message import EmailMessage
from typing import Any

from app.config import settings
from app.gmail.models import GmailAccessRequest, GmailConnection
from app.users.models import User

log = logging.getLogger(__name__)

# A repeated request inside this window updates the stored request but sends no second email.
RENOTIFY_AFTER = timedelta(hours=24)
GOOGLE_TEST_USERS_URL = 'https://console.cloud.google.com/auth/audience'


def _iso(value: datetime | None) -> str | None:
    if value is None:
        return None
    return (value if value.tzinfo else value.replace(tzinfo=UTC)).isoformat()


async def access_for(user: User) -> dict[str, Any]:
    """{'approved': bool, 'request': {...} | None} for the Gmail status response."""
    request = await GmailAccessRequest.find_one(GmailAccessRequest.user_id == user.id, ignore_cache=True)
    allowlist = settings.gmail_allowlist
    approved = (
        not allowlist
        or user.email.lower() in allowlist
        or (request is not None and request.status == 'approved')
        or await GmailConnection.find_one(GmailConnection.user_id == user.id).exists()
    )
    return {
        'approved': approved,
        'request': None if request is None else {
            'email': request.email, 'status': request.status, 'requestedAt': _iso(request.requested_at),
        },
    }


def _send_email(subject: str, body: str) -> None:
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = settings.smtp_from or settings.smtp_user or settings.gmail_access_notify_to
    msg['To'] = settings.gmail_access_notify_to
    msg.set_content(body)
    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=20) as smtp:
        smtp.starttls()
        if settings.smtp_user and settings.smtp_password:
            smtp.login(settings.smtp_user, settings.smtp_password)
        smtp.send_message(msg)


def notification(user: User, request: GmailAccessRequest) -> tuple[str, str]:
    subject = f'FlowJob: Gmail access request from {request.email}'
    body = '\n'.join([
        'Someone asked to connect Gmail to FlowJob.',
        '',
        f'Name: {user.full_name}',
        f'FlowJob account: {user.email}',
        f'Gmail to add: {request.email}',
        f"Note: {request.note or '-'}",
        f"Requested: {request.requested_at.strftime('%Y-%m-%d %H:%M UTC')}",
        '',
        'To approve:',
        f'1. Add {request.email} as a test user: {GOOGLE_TEST_USERS_URL}',
        '2. In MongoDB, set this request\'s status to "approved" (collection gmail_access_requests),',
        '   or add the FlowJob account email to GMAIL_ACCESS_ALLOWLIST on Render.',
        '3. Let them know they can click Connect Gmail.',
    ])
    return subject, body


async def notify(user: User, request: GmailAccessRequest) -> bool:
    """Email the team. Never raises: the stored request is what counts."""
    if not settings.smtp_host:
        log.warning('Gmail access request from %s stored; SMTP is not configured, so no email was sent.',
                    request.email)
        return False
    subject, body = notification(user, request)
    try:
        await asyncio.to_thread(_send_email, subject, body)
    except Exception:  # noqa: BLE001 - a mail outage must not fail the user's request
        log.exception('Could not email the Gmail access request from %s', request.email)
        return False
    return True


async def request_access(user: User, email: str, note: str | None) -> GmailAccessRequest:
    now = datetime.now(UTC)
    request = await GmailAccessRequest.find_one(GmailAccessRequest.user_id == user.id, ignore_cache=True)
    if request is None:
        request = GmailAccessRequest(user_id=user.id, account_email=user.email, email=email, note=note)
        await request.insert()
        should_notify = True
    else:
        changed = request.email != email
        request.email, request.note, request.account_email = email, note, user.email
        if request.status != 'approved':
            request.requested_at = now
        last = request.notified_at.replace(tzinfo=UTC) if request.notified_at and not request.notified_at.tzinfo \
            else request.notified_at
        should_notify = request.status != 'approved' and (changed or last is None or now - last > RENOTIFY_AFTER)
        await request.save()
    if should_notify and await notify(user, request):
        request.notified_at = now
        await request.save()
    return request
