"""The three-agent CrewAI Flow: plan -> automate -> synthesize.

A natural-language query goes in; a plain-English answer comes out. In
between, three specialized agents hand off to each other:

1. **Planner** turns the query into a structured (website_url, task) plan.
2. **Browser Automation Specialist** executes that plan with the Stagehand
   tool, which drives a real browser.
3. **Response Synthesis Specialist** turns the raw automation result into a
   clean, user-facing answer.
"""

from __future__ import annotations

from typing import Any

from crewai import LLM, Agent, Crew, Task
from crewai.flow.flow import Flow, listen, start
from crewai.tools import tool
from pydantic import BaseModel

from src.automation_plan import AutomationPlan, resolve_website_url
from src.browser_tool import run_browser_task
from src.config import load_config

_config = load_config()


@tool("Stagehand Browser Tool")
def stagehand_browser_tool(task_description: str, website_url: str) -> str:
    """A tool that interacts with a real web browser to carry out
    `task_description` on `website_url`, powered by Stagehand.

    Args:
        task_description: What to do once on the page.
        website_url: The URL to navigate to first.

    Returns:
        The result of the browser automation task.
    """
    return run_browser_task(task_description, website_url)


class BrowserAutomationFlowState(BaseModel):
    query: str = ""
    result: str = ""


class BrowserAutomationFlow(Flow[BrowserAutomationFlowState]):
    """Query -> plan -> automate -> synthesize, via three specialized CrewAI
    agents wired together with `@start`/`@listen`."""

    @start()
    def start_flow(self) -> dict[str, Any]:
        print(f"Flow started with query: {self.state.query}")
        return {"query": self.state.query}

    @listen(start_flow)
    def plan_task(self, inputs: dict[str, Any]) -> dict[str, Any]:
        print("--- Using Automation Planner to plan the task ---")

        planner_agent = Agent(
            role="Automation Planner Specialist",
            goal="Plan the automation task for the user's query.",
            backstory=(
                "You are a browser automation specialist that plans the "
                "automation task for the user's query."
            ),
            llm=LLM(model=_config.planner_model),
        )

        task = Task(
            description=(
                "Analyze the following user query and determine the website url "
                f"and the task description: '{inputs['query']}'."
            ),
            agent=planner_agent,
            output_pydantic=AutomationPlan,
            expected_output=(
                "A JSON object with the following format:\n"
                "{\n"
                '  "task_description": "<brief description of what needs to be done>",\n'
                '  "website_url": "<URL of the target website>"\n'
                "}"
            ),
        )

        crew = Crew(agents=[planner_agent], tasks=[task], verbose=True)
        result = crew.kickoff()
        plan: AutomationPlan = result.pydantic

        return {
            "task_description": plan.task_description,
            "website_url": resolve_website_url(plan.website_url, _config.fallback_url),
        }

    @listen(plan_task)
    def handle_browser_automation(self, inputs: dict[str, Any]) -> dict[str, Any]:
        print("--- Delegating to Browser Automation Specialist ---")

        automation_agent = Agent(
            role="Browser Automation Specialist",
            goal="Execute browser automation using the Stagehand tool",
            backstory=(
                "You specialize in executing user-defined automation tasks on "
                "websites using the Stagehand tool."
            ),
            tools=[stagehand_browser_tool],
            llm=LLM(model=_config.automation_model),
        )

        task = Task(
            description=(
                "Perform the following browser automation task:\n\n"
                f"Website: {inputs['website_url']}\n"
                f"Task: {inputs['task_description']}\n\n"
                "Use the Stagehand tool to complete this task accurately."
            ),
            agent=automation_agent,
            expected_output=(
                "A string containing the result of executing the browser "
                "automation task using Stagehand."
            ),
            markdown=True,
        )

        crew = Crew(agents=[automation_agent], tasks=[task], verbose=True)
        result = crew.kickoff()
        return {"result": str(result)}

    @listen(handle_browser_automation)
    def synthesize_result(self, inputs: dict[str, Any]) -> dict[str, Any]:
        print("--- Synthesizing Final Response ---")

        synthesis_agent = Agent(
            role="Response Synthesis Specialist",
            goal=(
                "Craft a clear, concise, and user-friendly response based on "
                "the tool calling output from the browser automation specialist."
            ),
            backstory="An expert in communication and assistance.",
            llm=LLM(model=_config.response_model),
        )

        task = Task(
            description=(
                "Review the following browser automation specialist result and "
                "present it as a generalized, coherent response for the end "
                f"user:\n\n{inputs['result']}"
            ),
            expected_output="A concise, user-facing response of the browser automation result.",
            agent=synthesis_agent,
        )

        crew = Crew(agents=[synthesis_agent], tasks=[task], verbose=True)
        final_result = crew.kickoff()
        return {"result": str(final_result)}
