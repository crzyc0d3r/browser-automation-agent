"""Environment-driven configuration for the browser automation flow.

Every model/behavior knob is read from an environment variable with a
sensible default, so the flow can be reconfigured (e.g. swap which model
plans vs. which model automates) without touching code.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

DEFAULT_PLANNER_MODEL = "ollama/gpt-oss"
DEFAULT_AUTOMATION_MODEL = "openai/gpt-4"
DEFAULT_RESPONSE_MODEL = "ollama/gpt-oss"
DEFAULT_STAGEHAND_MODEL = "gpt-4o"
DEFAULT_FALLBACK_URL = "https://www.google.com"


@dataclass(frozen=True)
class FlowConfig:
    planner_model: str
    automation_model: str
    response_model: str
    stagehand_model: str
    fallback_url: str
    openai_api_key: str | None
    model_api_key: str | None


def load_config() -> FlowConfig:
    """Read configuration from the environment (see .env.example)."""
    openai_api_key = os.environ.get("OPENAI_API_KEY")
    return FlowConfig(
        planner_model=os.environ.get("PLANNER_MODEL", DEFAULT_PLANNER_MODEL),
        automation_model=os.environ.get("AUTOMATION_MODEL", DEFAULT_AUTOMATION_MODEL),
        response_model=os.environ.get("RESPONSE_MODEL", DEFAULT_RESPONSE_MODEL),
        stagehand_model=os.environ.get("STAGEHAND_MODEL", DEFAULT_STAGEHAND_MODEL),
        fallback_url=os.environ.get("FALLBACK_URL", DEFAULT_FALLBACK_URL),
        openai_api_key=openai_api_key,
        # MODEL_API_KEY drives the Stagehand computer-use agent; fall back to
        # OPENAI_API_KEY so a single key works if you only set one.
        model_api_key=os.environ.get("MODEL_API_KEY") or openai_api_key,
    )
