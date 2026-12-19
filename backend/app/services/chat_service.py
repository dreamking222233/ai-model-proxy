"""User chat model metadata, routing and dispatch for authenticated site users."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy.orm import Session

from app.core.exceptions import ServiceException
from app.models.channel import Channel
from app.models.model import ModelChannelMapping, ModelGroup, ModelOverrideRule, UnifiedModel
from app.services.model_group_routing_service import ModelGroupRouteContext
from app.services.model_service import ModelService


def model_metadata(db: Session, m: UnifiedModel) -> dict:
    return {
        "id": m.id,
        "model_name": m.model_name,
        "display_name": m.display_name or m.model_name,
        "model_type": m.model_type,
        "model_series": getattr(m, "model_series", None) or ModelService.infer_model_series(m.model_name),
        "model_category": getattr(m, "model_category", None),
        "protocol_type": m.protocol_type,
        "max_tokens": m.max_tokens,
        "billing_type": m.billing_type,
        "request_price": float(getattr(m, "request_price", 0) or 0),
        "image_credit_multiplier": float(m.image_credit_multiplier or 1),
        "image_resolution_rules": (
            ModelService.list_image_resolution_rules(db, m.id)
            if ModelService.supports_image_resolution_rules(
                m.model_name,
                m.model_type,
                m.billing_type,
            )
            else []
        ),
        "image_size_capabilities": (
            list(ModelService.get_image_resolution_capabilities(m.model_name))
            if m.model_type == "image"
            else []
        ),
        "video_size_capabilities": (
            list(ModelService.get_video_size_capabilities(m.model_name))
            if m.model_type == "video"
            else []
        ),
        "video_seconds_capabilities": (
            list(ModelService.get_video_seconds_capabilities(m.model_name))
            if m.model_type == "video"
            else []
        ),
    }


def mapping_metadata(m: UnifiedModel, mapping_rows: list) -> dict:
    mappings = [row[0] for row in mapping_rows]
    video_workbench_capabilities = {}
    image_workbench_capabilities = {}
    if m.model_type == "video":
        video_workbench_capabilities = ModelService.merge_video_workbench_capabilities([
            ModelService.resolve_video_workbench_capabilities(
                m.model_name,
                provider_variant=getattr(channel, "provider_variant", None),
                actual_model_name=mapping.actual_model_name,
            )
            for mapping, channel in mapping_rows
        ])
    if m.model_type == "image":
        image_workbench_capabilities = ModelService.merge_image_workbench_capabilities([
            ModelService.resolve_image_workbench_capabilities(
                m.model_name,
                provider_variant=getattr(channel, "provider_variant", None),
                actual_model_name=mapping.actual_model_name,
            )
            for mapping, channel in mapping_rows
        ])

    api_type = "openai"
    if m.model_type == "chat":
        has_chat_completions = False
        for mp in mappings:
            actual = mp.actual_model_name or ""
            if not actual.startswith("responses:"):
                has_chat_completions = True
                break
        api_type = "openai" if has_chat_completions else "anthropic"

    return {
        "api_type": api_type,
        "video_workbench_capabilities": video_workbench_capabilities,
        "image_workbench_capabilities": image_workbench_capabilities,
        "supports_image_edit": (
            bool(image_workbench_capabilities.get("supports_edit"))
            if image_workbench_capabilities
            else ModelService.supports_image_edit(m.model_name)
        ) if m.model_type == "image" else False,
    }


def _chat_protocol(rows: list) -> str | None:
    """Native channels only accept their own protocol. Normal channels can bridge."""
    from app.services.channel_passthrough_service import ChannelPassthroughService

    supported = set()
    for mapping, channel in rows:
        if channel.passthrough_enabled:
            for protocol in ("openai", "anthropic"):
                if ChannelPassthroughService._channel_supports_protocol(
                    channel, protocol, mapping.actual_model_name
                ):
                    supported.add(protocol)
        elif (mapping.actual_model_name or "").lower().startswith(("responses:", "messages:")):
            supported.add("anthropic")
        else:
            supported.add("openai")
    if "openai" in supported:
        return "openai"
    return "anthropic" if supported else None


def chat_catalog(db: Session) -> list[dict]:
    """Return live mappings grouped by model and route, including non-default-only models."""
    rows = (
        db.query(UnifiedModel, ModelGroup, ModelChannelMapping, Channel)
        .select_from(UnifiedModel)
        .join(ModelChannelMapping, ModelChannelMapping.unified_model_id == UnifiedModel.id)
        .join(ModelGroup, ModelGroup.id == ModelChannelMapping.group_id)
        .join(Channel, Channel.id == ModelChannelMapping.channel_id)
        .filter(
            UnifiedModel.enabled == 1,
            UnifiedModel.model_type.in_(("chat", "image", "video")),
            ModelGroup.enabled == 1,
            ModelGroup.model_series == UnifiedModel.model_series,
            ModelChannelMapping.enabled == 1,
            Channel.enabled == 1,
        )
        .order_by(UnifiedModel.model_type, UnifiedModel.model_name, ModelGroup.is_default.desc(),
                  ModelGroup.sort_order, ModelGroup.id, Channel.priority, Channel.id)
        .all()
    )
    now = datetime.utcnow()
    grouped = {}
    for model, group, mapping, channel in rows:
        if ModelService.is_channel_available(channel, now):
            grouped.setdefault((model, group), []).append((mapping, channel))

    # Resolve enabled override targets once for the entire catalog. Native channels
    # dispatch the original name, while managed channels dispatch the resolved model.
    overrides = (
        db.query(ModelOverrideRule.source_pattern, UnifiedModel)
        .join(UnifiedModel, ModelOverrideRule.target_unified_model_id == UnifiedModel.id)
        .filter(ModelOverrideRule.enabled == 1, UnifiedModel.enabled == 1)
        .order_by(ModelOverrideRule.priority.asc())
        .all()
    )
    result = {}
    for (model, group), mappings in grouped.items():
        target = next((m for pattern, m in overrides
                       if ModelService.override_matches(pattern, model.model_name)), model)
        if target.model_series != model.model_series or target.model_type != model.model_type:
            continue
        # Mirror the billing modes accepted by the image and video handlers.
        if target.model_type == "image" and target.billing_type != "image_credit":
            continue
        if target.model_type == "video" and (target.billing_type or "image_credit") not in {
            "image_credit", "request", "free",
        }:
            continue
        if target.id != model.id:
            target_rows = grouped.get((target, group), [])
            if model.model_type == "chat":
                mappings = ([(mp, ch) for mp, ch in mappings if ch.passthrough_enabled]
                            + [(mp, ch) for mp, ch in target_rows if not ch.passthrough_enabled])
            else:
                mappings = target_rows
            if not mappings:
                continue
        capabilities = mapping_metadata(target, mappings)
        if model.model_type == "chat":
            protocol = _chat_protocol(mappings)
            if not protocol:
                continue
            capabilities["api_type"] = protocol
        if model.id not in result:
            result[model.id] = {
                **model_metadata(db, target), "id": model.id, "model_name": model.model_name,
                "display_name": model.display_name or model.model_name, "groups": [],
            }
        result[model.id]["groups"].append({
            "id": group.id,
            "name": group.name,
            "multiplier": float(group.multiplier),
            "is_default": bool(group.is_default),
            **capabilities,
        })
    return list(result.values())


def resolve_chat_route(db: Session, model_name: str, group_id: int, model_type: str) -> ModelGroupRouteContext:
    """Validate the current database state and freeze the selected group for this request."""
    from app.services.model_group_routing_service import ModelGroupRoutingService

    model = ModelService.get_enabled_model_by_name(db, model_name)
    if not model or model.model_type != model_type:
        raise ServiceException(404, "模型不可用，请重新选择模型", "MODEL_NOT_FOUND")
    group = db.query(ModelGroup).filter(ModelGroup.id == group_id, ModelGroup.enabled == 1).first()
    if not group:
        raise ServiceException(403, "所选分组已不可用，请重新选择分组", "MODEL_GROUP_UNAVAILABLE")
    if model.model_series != group.model_series:
        raise ServiceException(403, "所选分组与模型系列不匹配", "MODEL_GROUP_SERIES_MISMATCH")
    context = ModelGroupRouteContext(
        model_id=model.id, model_name=model.model_name, model_series=model.model_series,
        group_id=group.id, group_name=group.name, group_multiplier=group.multiplier,
        group_mode="chat",
    )
    ModelGroupRoutingService.assert_group_available(db, context)
    resolved = ModelService.resolve_model(db, model.model_name)
    if not resolved or resolved.model_type != model_type or resolved.model_series != model.model_series:
        raise ServiceException(403, "模型重定向与所选分组不匹配", "MODEL_GROUP_SERIES_MISMATCH")
    return context
