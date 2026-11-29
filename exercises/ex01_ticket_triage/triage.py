"""Exercise 01: ticket triage.

Implement `triage_ticket` so that it turns a raw customer message into a `TicketTriage`.
Read README.md in this folder for the business rules and how you are graded.

Rules of the game:
- Do NOT rename fields, change their types, or change the allowed values in TicketTriage.
  The tests check this contract. You MAY add descriptions, docstrings and validators.
- Use `voltline.models.get_model()` to create the model.
- Pass `config` through to your LangChain invoke call so your runs are traced in Langfuse.
"""

from __future__ import annotations

from typing import Annotated, Literal

from langchain_core.runnables import RunnableConfig
from pydantic import BaseModel, Field

from voltline.models import get_model  # noqa: F401  (you will need this)

Intent = Literal[
    "order_status",
    "return_or_refund",
    "damaged_or_defective",
    "billing_issue",
    "product_question",
    "account_issue",
    "complaint",
    "other",
]
Urgency = Literal["low", "medium", "high"]
Sentiment = Literal["positive", "neutral", "negative"]
OrderId = Annotated[str, Field(pattern=r"^VL-\d{5}$")]


class TicketTriage(BaseModel):
    intent: Intent
    urgency: Urgency
    sentiment: Sentiment
    language: str = Field(pattern=r"^[a-z]{2}$")
    order_ids: list[OrderId]
    refund_amount_eur: float | None
    requires_human: bool
    summary: str = Field(min_length=1, max_length=300)


SYSTEM_PROMPT = """TODO: write your system prompt here."""


def triage_ticket(ticket_text: str, config: RunnableConfig | None = None) -> TicketTriage:
    """Classify one customer message. Must always return a valid TicketTriage instance."""
    raise NotImplementedError("Exercise 01: implement triage_ticket")
