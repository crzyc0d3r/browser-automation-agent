# Browser Automation Agent

A local, multi-agent workflow that turns a plain-English request into a real
browser session and a clean answer: "find the top contributor on this GitHub
repo," "what's Tesla's stock price," "play a game of 2048" -- point it at any
site and it plans the task, drives a browser to complete it, and writes up
the result.

## Why this exists

The browser is still the most universal interface on the internet. Most
useful information and actions live behind a page, not an API: there's no
endpoint for "the current top contributor badge on this repo's page" or "the
score shown on this scoreboard widget." Computer-use / browser agents close
that gap by controlling a real browser the way a person would, which means
they work anywhere a person could -- no integration required per site.

This project wires three narrow, specialized agents together instead of
asking one model to plan *and* click *and* explain, which tends to produce
worse results at every step:

- A **planner** turns a vague request into a concrete `(website, task)` pair.
- A **browser automation specialist** executes that plan with a real,
  AI-driven browser tool.
- A **response synthesizer** turns whatever the browser session produced
  (often messy, tool-call-shaped text) into a short, readable answer.

## Built on

- **[Stagehand](https://docs.stagehand.dev/)** -- open-source AI browser
  automation (from the team at [Browserbase](https://www.browserbase.com/)).
  This project drives Stagehand's computer-use agent locally via Playwright.
- **[CrewAI](https://docs.crewai.com)** -- multi-agent orchestration; this
  project uses a CrewAI **Flow** (`@start`/`@listen`) to chain the three
  agents deterministically, with each agent still running its own
  single-purpose CrewAI Crew.
- **[Ollama](https://ollama.com/)** -- runs the planner and response-synthesis
  models locally (`gpt-oss` by default), so only the browser-driving step
  needs a paid API key.
- Adapted from the walkthrough at
  [`patchy631/ai-engineering-hub/web-browsing-agent`](https://github.com/patchy631/ai-engineering-hub/tree/main/web-browsing-agent),
  restructured here with typed config, a testable URL-fallback helper, and a
  CLI entry point.

## Architecture

```mermaid
flowchart LR
    U["User query\n(natural language)"] --> F["BrowserAutomationFlow.start_flow"]
    F --> PL["Planner Agent\n(Ollama gpt-oss)"]
    PL -->|"AutomationPlan\n{website_url, task_description}"| AU["Browser Automation Agent\n(OpenAI gpt-4)"]
    AU -->|"calls"| ST["Stagehand Browser Tool"]
    ST -->|"drives a real\nPlaywright browser"| WEB["Target website"]
    WEB --> ST
    ST -->|"result text"| AU
    AU --> SY["Response Synthesis Agent\n(Ollama gpt-oss)"]
    SY --> OUT["Final answer"]
```

## Code map

```
browser-automation-agent/
├── main.py                    # CLI entry point: python main.py "<query>"
├── prompts_examples.txt       # Sample queries used when no query is given
├── src/
│   ├── config.py               # Env-driven FlowConfig (model names, API keys, fallback URL)
│   ├── automation_plan.py      # AutomationPlan pydantic model + resolve_website_url() fallback logic
│   ├── browser_tool.py         # Stagehand wrapper: opens a browser, runs a computer-use agent, returns the result
│   └── flow.py                  # BrowserAutomationFlow: the 3-agent CrewAI Flow (Planner -> Automation -> Synthesis)
├── tests/
│   ├── test_automation_plan.py # Unit tests for the URL-fallback logic and the AutomationPlan model
│   ├── test_config.py           # Unit tests for config defaults and env var overrides
│   └── test_imports.py          # Import-level smoke tests for the crewai/stagehand-dependent modules
├── .env.example
├── requirements.txt
└── requirements-dev.txt
```

**How the pieces fit together:** `main.py` loads `.env`, picks a query (from
the CLI or `prompts_examples.txt`), and hands it to `flow.py`'s
`BrowserAutomationFlow`. The flow's three steps map 1:1 onto three CrewAI
`Agent`/`Task`/`Crew` triples: `plan_task` produces a `src.automation_plan.AutomationPlan`
(falling back to a safe default URL via `resolve_website_url` if the planner
leaves it blank), `handle_browser_automation` runs the plan through the
`stagehand_browser_tool`, which delegates to `src.browser_tool.run_browser_task`
(the actual Stagehand session), and `synthesize_result` turns the raw
automation output into the final answer. `src.config` centralizes every
model name and API key behind environment variables so swapping models
never requires touching `flow.py`.

## Run instructions

### 1. Set up credentials

```bash
cp .env.example .env
# edit .env: set OPENAI_API_KEY (and MODEL_API_KEY if different)
```

### 2. Install Ollama and pull the local model

The planner and response-synthesis agents run locally via Ollama by default:

```bash
curl -fsSL https://ollama.com/install.sh | sh   # or see ollama.com/download
ollama pull gpt-oss
```

### 3. Install Playwright (Stagehand drives it under the hood)

```bash
pip install -r requirements.txt
playwright install
```

### 4. Run it

```bash
python main.py "Extract the top contributor's username from this GitHub repository: https://github.com/browserbase/stagehand"

# or omit the query to run a random sample from prompts_examples.txt
python main.py
```

### 5. Run the tests

The test suite covers the pure-logic pieces (URL fallback, config, the
`AutomationPlan` model) plus import-level smoke tests for `flow.py` and
`browser_tool.py`, all of which run with no API keys and no browser:

```bash
pip install -r requirements-dev.txt
pytest -q
```

Actually driving a browser end-to-end additionally needs a running Ollama
server, a valid `OPENAI_API_KEY`/`MODEL_API_KEY`, and Playwright's browser
binaries installed (`playwright install`) -- see steps 1-3 above.

## Configuration reference

All of the following are read by `src/config.py`; every one has a default
except the API keys.

| Variable | Default | Purpose |
|---|---|---|
| `OPENAI_API_KEY` | *(none)* | Used by the Automation agent's LLM and as a fallback for `MODEL_API_KEY` |
| `MODEL_API_KEY` | falls back to `OPENAI_API_KEY` | Passed to Stagehand's computer-use agent |
| `PLANNER_MODEL` | `ollama/gpt-oss` | Model for the Planner agent |
| `AUTOMATION_MODEL` | `openai/gpt-4` | Model for the Browser Automation agent |
| `RESPONSE_MODEL` | `ollama/gpt-oss` | Model for the Response Synthesis agent |
| `STAGEHAND_MODEL` | `gpt-4o` | Model Stagehand itself uses for page understanding |
| `FALLBACK_URL` | `https://www.google.com` | Used when the planner doesn't produce a usable URL |
