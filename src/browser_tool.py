"""Stagehand-powered browser automation tool.

Wraps Stagehand's computer-use agent behind a single synchronous function so
CrewAI's synchronous `@tool` interface can call it: open a local (or
Browserbase-hosted) browser session, hand the task instruction to a
computer-use agent, and return whatever it reports back.
"""

from __future__ import annotations

import asyncio

import nest_asyncio
from stagehand import Stagehand, StagehandConfig

from src.config import load_config

# Allow nested event loops (needed when this runs inside an already-running
# loop, e.g. under CrewAI's own async orchestration).
nest_asyncio.apply()


def run_browser_task(task_description: str, website_url: str) -> str:
    """Navigate to `website_url` and carry out `task_description` with a
    Stagehand computer-use agent, returning its final result message."""
    config = load_config()

    async def _execute() -> str:
        stagehand: Stagehand | None = None
        try:
            stagehand_config = StagehandConfig(
                env="LOCAL",
                model_name=config.stagehand_model,
                self_heal=True,
                system_prompt=(
                    "You are a browser automation assistant that helps users "
                    "navigate websites effectively."
                ),
                model_client_options={"apiKey": config.model_api_key},
                verbose=1,
            )
            stagehand = Stagehand(stagehand_config)
            await stagehand.init()

            agent = stagehand.agent(
                model="computer-use-preview",
                provider="openai",
                instructions=(
                    "You are a helpful web navigation assistant that helps users "
                    "find information. Do not ask follow-up questions."
                ),
                options={"apiKey": config.model_api_key},
            )

            await stagehand.page.goto(website_url)
            result = await agent.execute(
                instruction=task_description,
                max_steps=20,
                auto_screenshot=True,
            )
            return result.message or "No specific result message was provided."
        finally:
            if stagehand is not None:
                await stagehand.close()

    return asyncio.run(_execute())
