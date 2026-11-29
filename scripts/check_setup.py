"""Check that your environment is ready: `make check`."""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # so Windows can print the check marks

from voltline.config import REPO_ROOT, get_settings  # noqa: E402

OK, FAIL, WARN = "\033[32m✔\033[0m", "\033[31m✘\033[0m", "\033[33m!\033[0m"


def _mask(value: str | None) -> str:
    if not value:
        return "-"
    return value[:7] + "…" + value[-4:] if len(value) > 14 else "…" * 3


def main() -> int:
    s = get_settings()
    problems = 0

    env_file = REPO_ROOT / ".env"
    if env_file.exists():
        from dotenv import dotenv_values

        in_file = {k: v for k, v in dotenv_values(env_file).items() if v}
        print(f"{OK} .env found (read-only: this script never modifies it)")
        for key in (
            "ANTHROPIC_API_KEY",
            "LANGFUSE_PUBLIC_KEY",
            "LANGFUSE_SECRET_KEY",
            "LANGFUSE_BASE_URL",
        ):
            value = os.environ.get(key)
            source = ".env" if key in in_file else ("shell/IDE environment" if value else "not set")
            shown = value if key == "LANGFUSE_BASE_URL" else _mask(value)
            print(f"    {key:<20} {shown:<34} from {source}")
    else:
        print(f"{WARN} no .env file. Run: cp .env.example .env  (then fill it in)")

    if s.db_path.exists():
        print(f"{OK} database at {s.db_path}")
    else:
        print(f"{FAIL} database missing. Run: make seed")
        problems += 1

    if not s.has_anthropic:
        print(f"{FAIL} ANTHROPIC_API_KEY not set")
        problems += 1
    else:
        from voltline.models import get_model

        for name in ("haiku",):
            try:
                reply = get_model(name, max_tokens=50).invoke("Reply with the single word: pong").text
                print(f"{OK} {name}: model replied {reply.strip()[:30]!r}")
            except Exception as exc:  # noqa: BLE001
                print(f"{FAIL} {name}: {type(exc).__name__}: {exc}")
                problems += 1

    if not s.has_langfuse:
        print(f"{WARN} Langfuse keys not set: tracing disabled")
    else:
        try:
            from langfuse import get_client

            if get_client().auth_check():
                print(f"{OK} Langfuse reachable at {s.langfuse_base_url or 'default host'}")
            else:
                print(f"{FAIL} Langfuse auth check failed")
                problems += 1
        except Exception as exc:  # noqa: BLE001
            print(f"{FAIL} Langfuse: {type(exc).__name__}: {exc}")
            problems += 1

    print("\nAll good!" if problems == 0 else f"\n{problems} problem(s) found.")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
