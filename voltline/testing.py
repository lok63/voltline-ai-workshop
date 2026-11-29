"""Test utilities. You don't need to edit this file, but reading it helps you understand the tests."""

from __future__ import annotations

import importlib
import os
from types import ModuleType
from typing import Any, Sequence

from langchain_core.language_models.fake_chat_models import FakeMessagesListChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult


def load_exercise(module: str) -> ModuleType:
    """Import an exercise module, e.g. load_exercise("ex02_tool_calling_agent.agent").

    Normally loads your code from `exercises/`. Instructors can set
    VOLTLINE_USE_REFERENCE=1 to run the same tests against `reference/`.
    """
    root = "reference" if os.getenv("VOLTLINE_USE_REFERENCE") == "1" else "exercises"
    return importlib.import_module(f"{root}.{module}")


class ScriptedChatModel(FakeMessagesListChatModel):
    """A fake chat model that replays scripted AIMessages (including tool calls).

    Lets the tests drive your graph deterministically, with no API key and no cost.
    Every call records the messages it received in `.calls`, so tests can check
    what your graph actually sent to the model (system prompt, tool results, ...).
    """

    calls: list[list[BaseMessage]] = []
    bound_tools: list[Any] = []

    def __init__(self, responses: Sequence[AIMessage], **kwargs: Any) -> None:
        super().__init__(responses=list(responses), **kwargs)
        self.calls = []
        self.bound_tools = []

    def bind_tools(self, tools: Sequence[Any], **kwargs: Any) -> "ScriptedChatModel":
        self.bound_tools = list(tools)
        return self

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.calls.append(list(messages))
        if self.i >= len(self.responses):
            raise AssertionError(
                f"The graph called the model {self.i + 1} times, but the test only scripted "
                f"{len(self.responses)} responses. Is your graph looping when it should stop?"
            )
        response = self.responses[self.i]
        self.i += 1
        return ChatResult(generations=[ChatGeneration(message=response)])


def tool_call(name: str, args: dict[str, Any], call_id: str | None = None) -> dict[str, Any]:
    return {
        "name": name,
        "args": args,
        "id": call_id or f"call_{name}_{abs(hash(str(args))) % 10_000}",
        "type": "tool_call",
    }


def ai_tool_calls(*calls: dict[str, Any], content: str = "") -> AIMessage:
    return AIMessage(content=content, tool_calls=list(calls))


def tool_calls_made(messages: Sequence[BaseMessage]) -> list[dict[str, Any]]:
    """All tool calls the assistant made in a conversation, in order."""
    out: list[dict[str, Any]] = []
    for m in messages:
        if isinstance(m, AIMessage):
            out.extend(m.tool_calls)
    return out
