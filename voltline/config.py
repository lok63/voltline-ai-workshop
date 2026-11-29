"""Loads settings and secrets from the environment (and a local .env file).

Copy `.env.example` to `.env` and fill in your own keys. Never commit `.env`.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"

ENV_FILE = REPO_ROOT / ".env"

# Load .env once, on import. Values in .env WIN over variables already exported in your
# shell or IDE, so editing .env is always enough. (This file is only ever read, never written.)
load_dotenv(ENV_FILE, override=True)

# All tracing goes to Langfuse (see voltline/observability.py). LangChain has a second,
# built-in tracer that turns itself on from these env vars; force it off so traces are
# never sent anywhere except Langfuse.
for _var in ("LANGSMITH_TRACING", "LANGSMITH_TRACING_V2", "LANGCHAIN_TRACING", "LANGCHAIN_TRACING_V2"):
    os.environ[_var] = "false"

# The Anthropic SDK emits its own OpenTelemetry span per API call. Langfuse (OTel-based)
# would record it as a SECOND generation under LangChain's one, doubling every cost.
os.environ["ANTHROPIC_OPEN_TELEMETRY"] = "false"


@dataclass(frozen=True)
class Settings:
    anthropic_api_key: str | None
    langfuse_public_key: str | None
    langfuse_secret_key: str | None
    langfuse_base_url: str | None
    db_path: Path

    @property
    def has_anthropic(self) -> bool:
        return bool(self.anthropic_api_key)

    @property
    def has_langfuse(self) -> bool:
        return bool(self.langfuse_public_key and self.langfuse_secret_key)


def get_settings() -> Settings:
    """Read settings fresh every call, so tests can override env vars."""
    return Settings(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        langfuse_public_key=os.getenv("LANGFUSE_PUBLIC_KEY"),
        langfuse_secret_key=os.getenv("LANGFUSE_SECRET_KEY"),
        langfuse_base_url=os.getenv("LANGFUSE_BASE_URL") or os.getenv("LANGFUSE_HOST"),
        db_path=Path(os.getenv("VOLTLINE_DB_PATH", str(DATA_DIR / "voltline.db"))),
    )
