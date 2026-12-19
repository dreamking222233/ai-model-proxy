"""First-party chat uses site login. Public proxy endpoints still require API keys."""
from typing import Annotated

from fastapi import APIRouter, Depends, Path, Request
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from app.api.proxy.image_proxy import _parse_image_edit_form
from app.api.proxy.video_proxy import _parse_video_form
from app.core.dependencies import get_current_user, refresh_proxy_subscription
from app.database import get_db
from app.models.user import SysUser
from app.schemas.common import ResponseModel
from app.services.channel_passthrough_service import ChannelPassthroughService
from app.services.chat_service import chat_catalog, resolve_chat_route
from app.services.proxy_service import ProxyService

router = APIRouter(prefix="/api/user/chat", tags=["用户-AI 对话"])
GroupId = Annotated[int, Path(gt=0)]
Database = Annotated[Session, Depends(get_db)]
CurrentUser = Annotated[SysUser, Depends(get_current_user)]


class TextRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model: str = Field(min_length=1, max_length=128)
    messages: list[dict] = Field(min_length=1)
    stream: bool = True
    max_tokens: int | None = Field(None, gt=0)
    system: str | None = None


class ImageRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    model: str = Field(min_length=1, max_length=128)
    prompt: str = Field(min_length=1)
    image_size: str | None = None
    aspect_ratio: str | None = None
    response_format: str = "b64_json"
    n: int = Field(1, ge=1, le=1)


def _client_ip(request: Request):
    return request.client.host if request.client else None


def _proxy_user(db: Database, user: CurrentUser) -> SysUser:
    refresh_proxy_subscription(db, user)
    return user


ProxyUser = Annotated[SysUser, Depends(_proxy_user)]


@router.get("/catalog", response_model=ResponseModel)
def catalog(db: Database, user: CurrentUser):
    return ResponseModel(data=chat_catalog(db))


async def _dispatch_text(request, db, user, group_id, data, protocol):
    route = resolve_chat_route(db, data.model, group_id, "chat")
    body = data.model_dump(exclude_none=True)
    headers = {"content-type": "application/json"}
    if protocol == "anthropic":
        headers["anthropic-version"] = "2023-06-01"
    handler = (ProxyService.handle_anthropic_request if protocol == "anthropic"
               else ProxyService.handle_openai_request)
    response = await ChannelPassthroughService.dispatch_http(
        request, db, user, route, body, protocol,
        lambda payload, channel_ids: handler(
            db, user, route, payload, _client_ip(request),
            request_headers=headers, _allowed_channel_ids=channel_ids,
        ),
        site_chat_headers=headers,
    )
    response.headers["X-Accel-Buffering"] = "no"
    return response


@router.post("/{group_id}/completions")
async def completions(group_id: GroupId, data: TextRequest, request: Request, db: Database, user: ProxyUser):
    return await _dispatch_text(request, db, user, group_id, data, "openai")


@router.post("/{group_id}/messages")
async def messages(group_id: GroupId, data: TextRequest, request: Request, db: Database, user: ProxyUser):
    return await _dispatch_text(request, db, user, group_id, data, "anthropic")


@router.post("/{group_id}/images/generations")
async def generate_image(group_id: GroupId, data: ImageRequest, request: Request, db: Database, user: ProxyUser):
    route = resolve_chat_route(db, data.model, group_id, "image")
    return await ProxyService.handle_image_request(
        db, user, route, data.model_dump(exclude_none=True), _client_ip(request), request_headers={},
    )


@router.post("/{group_id}/images/edits")
async def edit_image(group_id: GroupId, request: Request, db: Database, user: ProxyUser):
    body = await _parse_image_edit_form(request)
    route = resolve_chat_route(db, body.get("model"), group_id, "image")
    return await ProxyService.handle_image_edit_request(
        db, user, route, body, _client_ip(request), request_headers={},
    )


@router.post("/{group_id}/created/video")
async def generate_video(group_id: GroupId, request: Request, db: Database, user: ProxyUser):
    body = await _parse_video_form(request)
    route = resolve_chat_route(db, body.get("model"), group_id, "video")
    return await ProxyService.handle_video_request_and_wait(
        db, user, route, body, _client_ip(request), request_headers={},
    )


@router.get("/videos/{video_id}/content")
async def video_content(video_id: str, request: Request, db: Database, user: ProxyUser):
    return await ProxyService.handle_video_content(
        db, user, None, video_id, _client_ip(request), request_headers={},
    )
