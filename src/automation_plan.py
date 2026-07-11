"""The planner agent's structured output, and the fallback logic applied to it."""

from __future__ import annotations

from pydantic import BaseModel

_INVALID_URL_VALUES = {"", "none", "null", "n/a"}


class AutomationPlan(BaseModel):
    """What the Planner agent must produce: a task description plus the
    website it applies to."""

    task_description: str
    website_url: str


def resolve_website_url(url: str | None, fallback: str = "https://www.google.com") -> str:
    """Fall back to a sane default when the planner didn't produce a usable
    URL (empty, or one of the placeholder strings a model sometimes emits
    instead of leaving the field blank)."""
    if not url or url.strip().lower() in _INVALID_URL_VALUES:
        return fallback
    return url.strip()
