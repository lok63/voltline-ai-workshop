"""Langfuse tracing helpers.

Pass `run_config(...)` as the `config` of any LangChain / LangGraph invoke call and
the whole run (LLM calls, tool calls, graph nodes) shows up as one trace in Langfuse:

    graph.invoke({"messages": [...]}, config=run_config(session_id="leo-ex02", tags=["ex02"]))

If the Langfuse keys are not configured, tracing is silently disabled.
"""

from __future__ import annotations

import functools
from typing import Any

from langchain_core.runnables import RunnableConfig

from voltline.config import get_settings


@functools.lru_cache(maxsize=1)
def _handler():
    if not get_settings().has_langfuse:
        return None
    from langfuse.langchain import CallbackHandler

    return CallbackHandler()


def get_langfuse_handler():
    """The shared Langfuse callback handler, or None if Langfuse is not configured."""
    return _handler()


def run_config(
    *,
    session_id: str | None = None,
    user_id: str | None = None,
    tags: list[str] | None = None,
    thread_id: str | None = None,
    metadata: dict[str, Any] | None = None,
    **extra: Any,
) -> RunnableConfig:
    """Build a RunnableConfig with Langfuse tracing attached.

    Args:
        session_id: groups traces into a Langfuse session (e.g. one chat conversation).
        user_id: shows up as the user in Langfuse.
        tags: Langfuse tags, e.g. ["ex02", "test"].
        thread_id: LangGraph checkpointer thread id (conversation memory).
        metadata: any extra metadata to attach to the trace.
        **extra: other RunnableConfig keys (e.g. recursion_limit).
    """
    meta: dict[str, Any] = dict(metadata or {})
    if session_id:
        meta["langfuse_session_id"] = session_id
    if user_id:
        meta["langfuse_user_id"] = user_id
    if tags:
        meta["langfuse_tags"] = list(tags)

    config: RunnableConfig = {"metadata": meta, **extra}  # type: ignore[typeddict-item]
    handler = get_langfuse_handler()
    if handler is not None:
        config["callbacks"] = [handler]
    if thread_id:
        config["configurable"] = {"thread_id": thread_id}
    return config


def flush() -> None:
    """Send buffered traces to Langfuse (call before a short script exits)."""
    if get_settings().has_langfuse:
        from langfuse import get_client

        get_client().flush()
