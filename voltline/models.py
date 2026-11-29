"""Chat model factory. Claude Haiku is the only model used in this workshop.

    from voltline.models import get_model

    llm = get_model()                  # Haiku
    llm = get_model(max_tokens=512)    # with extra options

Always create models through this factory. Everyone uses the same model, so results are comparable
and differences come from your engineering, not from paying for a bigger model.
"""

from __future__ import annotations

from typing import Any, Literal

from langchain_anthropic import ChatAnthropic

from voltline.config import get_settings

ModelName = Literal["haiku"]

MODEL_IDS: dict[str, str] = {"haiku": "claude-haiku-5-5"}

# USD per 1M tokens: (input, output)
PRICES: dict[str, tuple[float, float]] = {"haiku": (0.10, 0.50)}


class UnsupportedModelError(ValueError):
    pass


def get_model(name: ModelName = "haiku", **kwargs: Any) -> ChatAnthropic:
    """Return a ChatAnthropic instance for Claude Haiku.

    Args:
        name: "haiku", the only option.
        **kwargs: Extra ChatAnthropic options (e.g. max_tokens, timeout, max_retries).
            The model cannot be overridden.
    """
    if name not in MODEL_IDS:
        raise UnsupportedModelError(f"Model {name!r} is not available. This workshop only uses Haiku.")
    if "model" in kwargs or "model_name" in kwargs or "model" in (kwargs.get("model_kwargs") or {}):
        raise UnsupportedModelError("The model can't be changed: this workshop only uses Haiku.")
    if not get_settings().has_anthropic:
        raise RuntimeError("ANTHROPIC_API_KEY is not set. Copy .env.example to .env and add your key.")

    kwargs.setdefault("max_tokens", 4096)
    kwargs.setdefault("max_retries", 3)
    kwargs.setdefault("timeout", 120)
    return ChatAnthropic(model=MODEL_IDS[name], **kwargs)


def other_models(usage_by_model: dict[str, Any]) -> set[str]:
    """Models other than Haiku in the usage collected by LangChain's UsageMetadataCallbackHandler."""
    return {model_id for model_id in usage_by_model if not model_id.startswith(MODEL_IDS["haiku"])}


def usage_cost(usage_by_model: dict[str, Any]) -> float | None:
    """Cost in USD of the collected token usage, or None if a model other than Haiku was used."""
    if other_models(usage_by_model):
        return None
    price_in, price_out = PRICES["haiku"]
    return sum(
        (u.get("input_tokens", 0) * price_in + u.get("output_tokens", 0) * price_out) / 1e6
        for u in usage_by_model.values()
    )
