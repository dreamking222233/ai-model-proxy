"""Authenticated chat routing, without upstream access or real API keys."""
from contextlib import contextmanager
from datetime import datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from starlette.responses import JSONResponse, StreamingResponse

from app.api.user.chat import router
from app.core.dependencies import get_current_user
from app.core.exceptions import ServiceException, register_exception_handlers
from app.database import Base, get_db
from app.models.channel import Channel
from app.models.log import ConsumptionRecord, RequestCacheSummary, RequestLog, UserBalance
from app.models.model import ModelChannelMapping, ModelGroup, ModelOverrideRule, UnifiedModel
from app.models.user import SysUser, UserApiKey
from app.services.agent_service import AgentService
from app.services.channel_passthrough_service import ChannelPassthroughService
from app.services.chat_service import chat_catalog, resolve_chat_route
from app.services.proxy_service import ProxyService

BODY = {"model": "gpt-test", "messages": [{"role": "user", "content": "hello"}]}


@pytest.fixture
def db():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine, tables=[cls.__table__ for cls in (
        SysUser, UserApiKey, UserBalance, ConsumptionRecord, RequestLog, RequestCacheSummary,
        Channel, UnifiedModel, ModelChannelMapping, ModelGroup, ModelOverrideRule,
    )])
    factory = sessionmaker(engine, expire_on_commit=False)
    with factory() as session:
        session.add(SysUser(id=1, username="chat", email="chat@example.test", password_hash="fixture"))
        session.add(UserBalance(user_id=1, balance=Decimal(10), total_consumed=0))
        for mid, kind in [(1, "chat"), (2, "chat"), (3, "image"), (4, "video")]:
            session.add(UnifiedModel(id=mid, model_name="gpt-test" if mid == 1 else f"gpt-{mid}",
                                     billing_type={"image": "image_credit", "video": "request"}.get(kind, "token"),
                                     model_type=kind, model_series="gpt", input_price_per_million=10))
        for gid, series in [(11, "gpt"), (12, "gpt"), (13, "claude")]:
            session.add(ModelGroup(id=gid, model_series=series, code=f"g-{gid}", name=f"group-{gid}",
                                   multiplier=Decimal("2.5") if gid == 12 else 1, is_default=int(gid == 11)))
            session.add(Channel(id=gid, name=f"ch-{gid}", base_url="https://example.invalid",
                                api_key="fixture", protocol_type="openai", is_healthy=1))
        for mid, gid in [(1, 11), (1, 12), (2, 12), (3, 12), (4, 12)]:
            session.add(ModelChannelMapping(id=mid * 100 + gid, unified_model_id=mid, group_id=gid,
                                            channel_id=gid, actual_model_name="upstream"))
        session.commit()
        yield session
    engine.dispose()


@pytest.fixture
def client(db):
    app = FastAPI()
    register_exception_handlers(app)
    app.include_router(router)
    app.dependency_overrides[get_db] = lambda: db
    app.dependency_overrides[get_current_user] = lambda: db.get(SysUser, 1)
    with TestClient(app) as client:
        yield client


def test_catalog_includes_special_only_and_filters_live_routes(db, client):
    db.get(ModelChannelMapping, 112).actual_model_name = "responses:gpt"
    db.commit()
    response = client.get("/api/user/chat/catalog")
    assert response.status_code == 200
    data = {row["model_name"]: row["groups"] for row in response.json()["data"]}
    assert [(g["id"], g["is_default"], g["api_type"]) for g in data["gpt-test"]] == [
        (11, True, "openai"), (12, False, "anthropic")]
    assert [g["id"] for g in data["gpt-2"]] == [12]
    assert data["gpt-2"][0]["multiplier"] == 2.5
    assert "example.invalid" not in response.text and "api_key" not in response.text
    db.get(Channel, 12).circuit_breaker_until = datetime.utcnow() + timedelta(minutes=2)
    assert [m["model_name"] for m in chat_catalog(db)] == ["gpt-test"]
    db.get(Channel, 11).is_healthy = 0
    assert chat_catalog(db) == []


def test_catalog_lists_only_supported_media_billing_modes(db):
    media = {row["model_type"]: row["billing_type"] for row in chat_catalog(db)}
    assert media["image"] == "image_credit" and media["video"] == "request"
    db.get(UnifiedModel, 3).billing_type = "request"
    db.get(UnifiedModel, 4).billing_type = "token"
    db.commit()
    assert {row["model_type"] for row in chat_catalog(db)} == {"chat"}


def test_login_and_site_are_required(client):
    del client.app.dependency_overrides[get_current_user]
    path = "/api/user/chat/12/completions"
    assert client.post(path, json=BODY).status_code == 401
    assert client.get("/api/user/chat/catalog", headers={"Authorization": "Bearer sk-fixture"}).status_code == 401
    with (patch("app.core.dependencies.verify_token", return_value={"sub": "1", "iat": 1, "jti": "j", "tv": 0}),
          patch("app.core.dependencies.AuthTokenRevocationService.is_revoked", return_value=False),
          patch.object(AgentService, "assert_user_matches_site",
                       side_effect=ServiceException(403, "站点不匹配", "AGENT_SITE_MISMATCH")) as check):
        assert client.post(path, headers={"Authorization": "Bearer fixture"}, json=BODY).status_code == 403
        check.assert_called_once()


def test_group_is_required_and_never_falls_back(client, db):
    for gid, status in [(0, 422), (999, 403), (13, 403)]:
        assert client.post(f"/api/user/chat/{gid}/completions", json=BODY).status_code == status
    assert client.post("/api/user/chat/11/completions", json={**BODY, "model": "gpt-2"}).status_code == 503
    db.get(ModelGroup, 12).enabled = 0
    db.commit()
    assert client.post("/api/user/chat/12/completions", json=BODY).status_code == 403
    assert client.post("/api/user/chat/11/completions", json={**BODY, "group_multiplier": 0}).status_code == 422
    assert client.post("/api/user/chat/11/completions", json={**BODY, "model": "gpt-3"}).status_code == 404


@pytest.mark.parametrize("endpoint,handler", [("completions", "handle_openai_request"), ("messages", "handle_anthropic_request")])
def test_stream_uses_selected_channel_without_key(client, db, endpoint, handler):
    async def chunks():
        yield b"data: hello\n\n"
    with patch.object(ProxyService, handler, return_value=StreamingResponse(chunks())) as proxy:
        response = client.post(f"/api/user/chat/12/{endpoint}", json=BODY)
        assert response.text == "data: hello\n\n"
        proxy.assert_awaited_once()
        assert proxy.call_args.kwargs["_allowed_channel_ids"] == [12]
        assert proxy.call_args.args[2].group_id == 12
        assert db.query(UserApiKey).count() == 0


def test_native_forwarding_only_uses_public_protocol_and_safe_headers(client, db):
    db.get(Channel, 12).passthrough_enabled = 1
    db.commit()
    with patch.object(ChannelPassthroughService, "forward_http", return_value=JSONResponse({})) as forward:
        result = client.post("/api/user/chat/12/completions?debug=1", json=BODY,
                             headers={"Authorization": "Bearer fixture", "Cookie": "site=session"})
        assert result.status_code == 200
        args = forward.call_args.args
        assert args[3].channel.id == 12
        assert args[6] == [(b"content-type", b"application/json")]
        assert args[7:9] == ("/v1/chat/completions", b"")
        assert b"group_id" not in args[5]


@pytest.mark.parametrize("path,handler,model", [
    ("images/generations", "handle_image_request", "gpt-3"),
    ("images/edits", "handle_image_edit_request", "gpt-3"),
    ("created/video", "handle_video_request_and_wait", "gpt-4"),
])
def test_media_routes(client, path, handler, model):
    payload = {"model": model, "prompt": "hello"}
    kwargs = {"json": payload} if path.endswith("generations") else {"data": payload}
    if path.endswith("edits"):
        kwargs["files"] = {"image": ("test.png", b"fixture", "image/png")}
    with patch.object(ProxyService, handler, return_value=JSONResponse({})) as proxy:
        response = client.post("/api/user/chat/12/" + path, **kwargs)
        assert response.status_code == 200
        assert proxy.call_args.args[2].group_id == 12
        assert proxy.call_args.kwargs["request_headers"] == {}


def test_foreign_video_rejected(client):
    with patch.dict(ProxyService._video_task_routes, {"foreign": {"user_id": 2}}), \
            patch.object(ProxyService, "_prune_video_task_routes"):
        assert client.get("/api/user/chat/videos/foreign/content").status_code == 403


def test_site_charge_equals_special_key_and_freezes_group(db):
    route = resolve_chat_route(db, "gpt-test", 12, "chat")
    user, model, channel = db.get(SysUser, 1), db.get(UnifiedModel, 1), db.get(Channel, 12)
    key = UserApiKey(id=9, key_hash="fixture", key_prefix="fixture", name="fixture", user_id=1,
                     group_mode="special", group_model_series="gpt", group_id=12)
    db.add(key)
    db.commit()
    key_context = ProxyService._resolve_group_billing_context(db, key, model)
    db.get(ModelGroup, 12).multiplier = 8
    db.commit()
    site_context = ProxyService._resolve_group_billing_context(db, route, model)
    assert site_context == key_context

    @contextmanager
    def scope():
        yield db
        db.commit()

    with (patch("app.services.proxy_service.session_scope", scope),
          patch("app.services.proxy_service.get_system_config", side_effect=lambda db, key, default=None: default),
          patch.object(ProxyService, "_record_success")):
        for label, identity in [("site", route), ("external", key)]:
            context = {**site_context, "global_price_multiplier_snapshot": 1,
                       "adjustment_price_multiplier_snapshot": 1, "price_adjustment_source_snapshot": "default"}
            ProxyService._deduct_balance_and_log_once(
                db, user, identity, model, label, "gpt-test", 10000, 0, channel, "127.0.0.1",
                10, is_stream=True, billing_context=context,
            )
    assert db.query(UserBalance).one().balance == Decimal("9.5")
    assert key.total_requests == 1 and key.total_cost == Decimal("0.25")
    assert db.query(UserApiKey).count() == 1
    assert [r.user_api_key_id for r in db.query(RequestLog).order_by(RequestLog.id)] == [None, 9]
    for row in db.query(ConsumptionRecord):
        assert row.group_id_snapshot == 12 and row.group_multiplier_snapshot == Decimal("2.5")
        assert row.total_cost == Decimal("0.25")


def test_catalog_uses_effective_mapping_when_model_is_redirected(db):
    db.add(ModelOverrideRule(id=1, name="alias", rule_type="exact", source_pattern="gpt-test",
                             target_unified_model_id=2))
    db.get(ModelChannelMapping, 212).actual_model_name = "responses:target"
    db.commit()
    source = next(row for row in chat_catalog(db) if row["model_name"] == "gpt-test")
    assert [(g["id"], g["api_type"]) for g in source["groups"]] == [(12, "anthropic")]
    db.get(UnifiedModel, 2).model_series = "claude"
    db.commit()
    assert "gpt-test" not in [row["model_name"] for row in chat_catalog(db)]
    with pytest.raises(ServiceException, match="重定向"):
        resolve_chat_route(db, "gpt-test", 12, "chat")
