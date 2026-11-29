"""Exercise 00: check your environment and make a first call."""

from __future__ import annotations

import pytest

from voltline.config import get_settings
from voltline.models import MODEL_IDS, UnsupportedModelError, get_model, other_models, usage_cost
from voltline.testing import load_exercise

hello = load_exercise("ex00_setup.hello")


def test_database_exists(temp_db):
    assert temp_db.exists()


@pytest.mark.parametrize("name", ["sonnet", "opus", "gpt-4o", "claude-sonnet-5-5", None])
def test_only_haiku_is_available(name, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    with pytest.raises(UnsupportedModelError):
        get_model(name)


@pytest.mark.parametrize(
    "kwargs",
    [
        {"model": "claude-sonnet-5-5"},
        {"model_name": "claude-sonnet-5-5"},
        {"model_kwargs": {"model": "claude-sonnet-5-5"}},
    ],
)
def test_model_cannot_be_overridden(kwargs, monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    with pytest.raises(UnsupportedModelError):
        get_model(**kwargs)


def test_factory_builds_haiku(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    assert get_model().model == get_model("haiku").model == MODEL_IDS["haiku"]


def test_other_models_are_detected():
    usage = {"input_tokens": 1_000_000, "output_tokens": 1_000_000}
    assert other_models({"claude-haiku-5-5": usage}) == set()
    assert usage_cost({"claude-haiku-5-5": usage}) == pytest.approx(0.60)
    assert other_models({"claude-haiku-5-5": usage, "claude-sonnet-5-5": usage}) == {"claude-sonnet-5-5"}
    assert usage_cost({"claude-sonnet-5-5": usage}) is None


def test_only_langfuse_tracing():
    import os

    assert all(
        os.environ.get(v) == "false" for v in ("LANGCHAIN_TRACING_V2", "LANGSMITH_TRACING")
    ), "Traces must only go to Langfuse."


def test_langfuse_configured():
    if not get_settings().has_langfuse:
        pytest.skip("LANGFUSE_PUBLIC_KEY / LANGFUSE_SECRET_KEY not set: tracing is disabled")


@pytest.mark.live
def test_ask_returns_text(trace_config):
    answer = hello.ask("Reply with exactly the word: pong", config=trace_config())
    assert isinstance(answer, str), "ask() must return a plain string, not an AIMessage."
    assert "pong" in answer.lower()
