#!/usr/bin/env python3
"""CLI entrypoint: run the browser automation flow for one natural-language query.

Usage:
    python main.py "Find the current stock price of Tesla"
    python main.py   # picks a random example from prompts_examples.txt
"""

from __future__ import annotations

import argparse
import asyncio
import random
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

EXAMPLES_PATH = Path(__file__).parent / "prompts_examples.txt"


def _pick_example() -> str:
    lines = [line.strip() for line in EXAMPLES_PATH.read_text().splitlines() if line.strip()]
    return random.choice(lines)


async def _run(query: str) -> str:
    from src.flow import BrowserAutomationFlow  # imported lazily: pulls in crewai/stagehand

    flow = BrowserAutomationFlow()
    flow.state.query = query
    result = await flow.kickoff_async()
    return result["result"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "query",
        nargs="?",
        help="Natural language automation task. Defaults to a random example.",
    )
    args = parser.parse_args()

    query = args.query or _pick_example()
    print(f"Query: {query}\n")

    result = asyncio.run(_run(query))
    print(f"\n{'=' * 50}\nFINAL RESULT\n{'=' * 50}\n{result}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
