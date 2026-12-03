"""Gmail access requests while the Google app only accepts listed test users."""
import pytest

from app.config import settings
from app.gmail import access
from app.gmail.models import GmailAccessRequest
from tests.gmail_fakes import BASE, fake_google, signup  # noqa: F401


def run(client, coro):
    async def wrapper():
        return await coro
    return client.portal.call(wrapper)


@pytest.fixture
def sent(monkeypatch):
    """Capture outgoing notification emails instead of talking to an SMTP server."""
    mails: list[tuple[str, str]] = []
    monkeypatch.setattr(settings, 'smtp_host', 'smtp.example.com')
    monkeypatch.setattr(access, '_send_email', lambda subject, body: mails.append((subject, body)))
    return mails


@pytest.fixture
def invite_only(monkeypatch):
    monkeypatch.setattr(settings, 'gmail_access_allowlist', 'Owner@Example.com, team@example.com')


def status(client, headers):
    return client.get(f'{BASE}/gmail', headers=headers).json()


def test_without_an_allowlist_everyone_may_connect(client, fake_google):
    headers = signup(client)
    assert status(client, headers)['access'] == {'approved': True, 'request': None}
    assert client.post(f'{BASE}/gmail/oauth/start', headers=headers, json={}).status_code == 200


def test_allowlisted_account_may_connect_case_insensitively(client, fake_google, invite_only):
    headers = signup(client, email='owner@example.com')
    assert status(client, headers)['access']['approved'] is True
    assert client.post(f'{BASE}/gmail/oauth/start', headers=headers, json={}).status_code == 200


def test_other_accounts_must_request_access_first(client, fake_google, invite_only, sent):
    headers = signup(client, email='visitor@example.com', name='Vera Visitor')
    assert status(client, headers)['access'] == {'approved': False, 'request': None}
    r = client.post(f'{BASE}/gmail/oauth/start', headers=headers, json={})
    assert r.status_code == 403 and 'Request access' in r.json()['detail']

    r = client.post(f'{BASE}/gmail/access-request', headers=headers,
                    json={'email': ' Vera.Visitor@Gmail.com ', 'note': 'Met you at ZPI Day'})
    assert r.status_code == 200, r.text
    req = r.json()['access']['request']
    assert r.json()['access']['approved'] is False
    assert req['email'] == 'vera.visitor@gmail.com' and req['status'] == 'pending' and req['requestedAt']

    assert len(sent) == 1
    subject, body = sent[0]
    assert 'vera.visitor@gmail.com' in subject
    assert 'visitor@example.com' in body and 'Vera Visitor' in body and 'Met you at ZPI Day' in body
    assert access.GOOGLE_TEST_USERS_URL in body
    # Still blocked until approved.
    assert client.post(f'{BASE}/gmail/oauth/start', headers=headers, json={}).status_code == 403


def test_repeated_requests_do_not_spam_the_team(client, fake_google, invite_only, sent):
    headers = signup(client, email='visitor@example.com')
    for _ in range(3):
        assert client.post(f'{BASE}/gmail/access-request', headers=headers,
                           json={'email': 'v@gmail.com'}).status_code == 200
    assert len(sent) == 1
    # A different address is a new request worth an email.
    client.post(f'{BASE}/gmail/access-request', headers=headers, json={'email': 'other@gmail.com'})
    assert len(sent) == 2
    assert run(client, GmailAccessRequest.find_all().count()) == 1


def test_an_approved_request_unlocks_connect(client, fake_google, invite_only, sent):
    headers = signup(client, email='visitor@example.com')
    client.post(f'{BASE}/gmail/access-request', headers=headers, json={'email': 'v@gmail.com'})

    async def approve():
        await GmailAccessRequest.get_pymongo_collection().update_many({}, {'$set': {'status': 'approved'}})
    run(client, approve())
    assert status(client, headers)['access']['approved'] is True
    assert client.post(f'{BASE}/gmail/oauth/start', headers=headers, json={}).status_code == 200


def test_request_is_stored_even_when_email_fails(client, fake_google, invite_only, monkeypatch):
    monkeypatch.setattr(settings, 'smtp_host', 'smtp.example.com')

    def broken(subject, body):
        raise OSError('mail server down')
    monkeypatch.setattr(access, '_send_email', broken)
    headers = signup(client, email='visitor@example.com')
    r = client.post(f'{BASE}/gmail/access-request', headers=headers, json={'email': 'v@gmail.com'})
    assert r.status_code == 200 and r.json()['access']['request']['status'] == 'pending'


def test_request_needs_a_valid_email_and_a_configured_server(client, fake_google, invite_only, sent):
    headers = signup(client, email='visitor@example.com')
    assert client.post(f'{BASE}/gmail/access-request', headers=headers, json={'email': 'nope'}).status_code == 422
    assert client.post(f'{BASE}/gmail/access-request', json={'email': 'v@gmail.com'}).status_code == 401
    assert sent == []


def test_request_rejected_when_gmail_is_unconfigured(client):
    headers = signup(client)
    assert client.post(f'{BASE}/gmail/access-request', headers=headers,
                       json={'email': 'v@gmail.com'}).status_code == 503
