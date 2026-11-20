"""Password recovery regression tests with private Redis and a recording mailer."""
from concurrent.futures import ThreadPoolExecutor
from contextlib import suppress
import shutil
import subprocess
import time
from types import SimpleNamespace
from unittest.mock import patch

import pytest
import redis
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

with patch.object(redis.Redis, "ping", return_value=True):
    from app.api.auth import router
from app.config import settings
from app.core.exceptions import ServiceException, register_exception_handlers
from app.core.redis_client import redis_client
from app.core.security import verify_password
from app.database import Base, get_db
from app.models.log import OperationLog
from app.models.user import SysUser
from app.services.agent_service import AgentService
from app.services.email_verification_service import EmailVerificationService
from app.services.password_reset_code_service import PasswordResetCodeService


@pytest.fixture(scope="module")
def cache(tmp_path_factory):
    binary = shutil.which("redis-server")
    if not binary:
        pytest.skip("Redis integration tests require redis-server")
    folder = tmp_path_factory.mktemp("reset")
    sock = str(folder / "redis.sock")
    proc = subprocess.Popen([binary, "--port", "0", "--unixsocket", sock, "--save", "",
                             "--appendonly", "no", "--dir", str(folder)], stdout=subprocess.DEVNULL)
    client = redis.Redis(unix_socket_path=sock, decode_responses=True)
    try:
        for _ in range(100):
            with suppress(redis.ConnectionError):
                if client.ping():
                    break
            time.sleep(0.02)
        assert client.ping()
        yield client
    finally:
        client.close()
        proc.terminate()
        proc.wait(timeout=10)


@pytest.fixture
def site(cache, monkeypatch):
    cache.flushdb()  # Private socket created by the fixture.
    monkeypatch.setattr(redis_client, "client", cache)
    monkeypatch.setattr(settings, "EMAIL_VERIFICATION_REQUIRED", False)
    monkeypatch.setattr(settings, "PASSWORD_RESET_ENABLED", True)
    monkeypatch.setattr(settings, "SMTP_HOST", "mail.invalid")
    monkeypatch.setattr(settings, "SMTP_FROM", "no-reply@example.com")
    mail = []
    monkeypatch.setattr(EmailVerificationService, "deliver_code", lambda email, code: mail.append((email, code)))
    monkeypatch.setattr(AgentService, "get_site_context_from_request", lambda db, host, **kw:
                        SimpleNamespace(site_scope="agent" if host == "agent.example.com" else "platform", agent_id=8))
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine, tables=[SysUser.__table__, OperationLog.__table__])
    factory = sessionmaker(bind=engine)
    with factory.begin() as db:
        for uid, tenant in [(1, None), (2, 8)]:
            db.add(SysUser(id=uid, username=f"member{uid}", email=f"member{uid}@example.com",
                           password_hash="original", token_version=0, agent_id=tenant, status=1))
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(router)

    def session():
        with factory() as db:
            yield db
    app.dependency_overrides[get_db] = session
    with TestClient(app) as client:
        yield client, factory, mail
    engine.dispose()


def identity(uid=1):
    return {"username": f"member{uid}", "email": f"member{uid}@example.com"}


def issue(client, uid=1, host="platform.example.com"):
    return client.post("/api/auth/email-code", headers={"host": host},
                       json={**identity(uid), "purpose": "password_reset"})


def reset(client, details, host="platform.example.com", **fields):
    return client.post("/api/auth/forgot-password", headers={"host": host},
                       json={**details, "new_password": "sample-passphrase", **fields})


@pytest.mark.parametrize("uid,host", [(1, "platform.example.com"), (2, "agent.example.com")])
def test_mandatory_code_and_successful_reset(site, uid, host):
    client, factory, mail = site
    assert reset(client, identity(uid), host).status_code == 422
    assert issue(client, uid, host).is_success
    address, code = mail.pop()
    assert address == identity(uid)["email"]
    assert reset(client, identity(uid), host, email_code="１２３４５６").status_code == 422
    with factory() as db:
        assert (db.get(SysUser, uid).password_hash, db.get(SysUser, uid).token_version) == ("original", 0)
    assert reset(client, identity(uid), host, email_code=code).is_success
    assert not reset(client, identity(uid), host, email_code=code).is_success
    with factory() as db:
        user = db.get(SysUser, uid)
        assert user.token_version == 1 and verify_password("sample-passphrase", user.password_hash)
        assert db.query(OperationLog).filter_by(action="password_reset", user_id=uid).count() == 1


def test_mismatch_replay_and_concurrent_consumption(site, cache):
    client, factory, mail = site
    assert issue(client, 2).is_success and not mail
    assert issue(client).is_success
    code = mail[-1][1]
    assert issue(client).status_code == 429
    with factory() as db:
        user = db.get(SysUser, 1)
        db.expunge(user)
    def consume():
        try:
            PasswordResetCodeService.consume(user, code)
            return True
        except ServiceException:
            return False
    with ThreadPoolExecutor(max_workers=6) as pool:
        assert sum(pool.map(lambda _: consume(), range(12))) == 1


def test_resend_attempt_limit_and_expiry(site, cache, monkeypatch):
    client, factory, mail = site
    numbers = iter([111111, 222222, 333333])
    monkeypatch.setattr("app.services.password_reset_code_service.secrets.randbelow", lambda _: next(numbers))
    assert issue(client).is_success
    cooldown = next(k for k in cache.scan_iter("password_reset:send:*") if not k.endswith(":hour"))
    cache.delete(cooldown)
    assert issue(client).is_success
    with factory() as db:
        user = db.get(SysUser, 1)
        for code in [mail[0][1]] + ["000000"] * 4 + [mail[1][1]]:
            with pytest.raises(ServiceException):
                PasswordResetCodeService.consume(user, code)
        cache.delete(cooldown)
        assert issue(client).is_success
        cache.pexpire(PasswordResetCodeService._challenge(user), 1)
        time.sleep(0.01)
        with pytest.raises(ServiceException):
            PasswordResetCodeService.consume(user, mail[-1][1])


def test_delivery_failure_and_store_outage(site, cache, monkeypatch):
    client, factory, mail = site
    def failed_delivery(email, code):
        mail.append((email, code))
        raise ServiceException(503, "delivery failed")
    monkeypatch.setattr(EmailVerificationService, "deliver_code", failed_delivery)
    assert issue(client).status_code == 503
    assert reset(client, identity(), email_code=mail[0][1]).status_code == 400
    monkeypatch.setattr(redis_client, "client", None)
    assert reset(client, identity(), email_code=mail[0][1]).status_code == 503
    with factory() as db:
        assert db.get(SysUser, 1).password_hash == "original"
        assert db.get(SysUser, 1).token_version == 0
        assert db.query(OperationLog).count() == 0


def test_commit_failure_rolls_back_and_code_cannot_be_reused(site, monkeypatch):
    from sqlalchemy import event
    from sqlalchemy.exc import SQLAlchemyError
    from app.services.auth_service import AuthService

    client, factory, mail = site
    assert issue(client).is_success
    with factory() as db:
        def fail_flush(*_):
            raise SQLAlchemyError("simulated audit failure")
        event.listen(db, "before_flush", fail_flush)
        with pytest.raises(SQLAlchemyError):
            AuthService.reset_password_by_identity(
                db, **identity(), new_password="sample-passphrase", email_code=mail[0][1])
        db.rollback()
    with factory() as db:
        assert db.get(SysUser, 1).password_hash == "original"
        assert db.get(SysUser, 1).token_version == 0
        assert db.query(OperationLog).count() == 0
    assert reset(client, identity(), email_code=mail[0][1]).status_code == 400


def test_old_session_version_and_different_mailbox_cannot_use_code(site):
    client, factory, mail = site
    assert issue(client).is_success
    code = mail[0][1]
    assert not reset(client, identity(2), "agent.example.com", email_code=code).is_success
    with factory.begin() as db:
        db.get(SysUser, 1).token_version += 1
    assert not reset(client, identity(), email_code=code).is_success
    with factory() as db:
        assert db.get(SysUser, 1).password_hash == "original"


def test_unconfigured_mail_and_registration_policy(site, monkeypatch):
    client, _, mail = site
    monkeypatch.setattr(settings, "SMTP_HOST", "")
    assert issue(client).status_code == 503
    assert client.post("/api/auth/email-code", json={"email": "member1@example.com"}).status_code == 400
    assert not mail


def test_release_gate_also_blocks_an_issued_code(site, monkeypatch):
    client, factory, mail = site
    assert issue(client).is_success
    monkeypatch.setattr(settings, "PASSWORD_RESET_ENABLED", False)
    assert issue(client).status_code == 503
    assert reset(client, identity(), email_code=mail[0][1]).status_code == 503
    with factory() as db:
        assert db.get(SysUser, 1).password_hash == "original"


def test_tls_and_unmatched_request_do_not_spend_user_quota(site, monkeypatch):
    client, _, mail = site
    assert issue(client, 2).is_success and not mail
    assert issue(client, 2, "agent.example.com").is_success and len(mail) == 1
    monkeypatch.setattr(settings, "SMTP_USE_TLS", False)
    assert issue(client).status_code == 503 and len(mail) == 1


@pytest.mark.parametrize("operation", ["login", "change"])
def test_concurrent_reset_wins_over_old_password_operation(site, monkeypatch, operation):
    from app.core.security import verify_token
    from app.services.auth_service import AuthService

    _, factory, _ = site
    with factory() as db:
        def reset_after_old_password_read(*_):
            db.query(SysUser).filter_by(id=1).update({
                SysUser.token_version: 1, SysUser.password_hash: "recovered",
            }, synchronize_session=False)
            # Simulate an independent committed write while the ORM holds the old value.
            return True

        monkeypatch.setattr("app.services.auth_service.verify_password", reset_after_old_password_read)
        monkeypatch.setattr(AgentService, "assert_user_matches_site", lambda *a, **k: None)
        if operation == "login":
            result = AuthService.login(db, "member1", "old-password")
            assert verify_token(result["token"])["tv"] == 0
            assert db.get(SysUser, 1).token_version == 1
        else:
            with pytest.raises(ServiceException) as error:
                AuthService.change_password(db, 1, "old-password", "new-password")
            assert error.value.error_code == "PASSWORD_CHANGE_STALE"
