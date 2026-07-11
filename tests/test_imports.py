"""Import-level smoke tests for the modules that depend on crewai/stagehand.

These don't run a real flow (that needs a live Ollama server, Playwright
browsers, and API keys) -- they just confirm the modules are syntactically
valid and that every CrewAI/Stagehand API they reference at import time
(decorators, class definitions, Pydantic models) actually exists in the
installed package versions.
"""


def test_browser_tool_module_imports():
    import src.browser_tool  # noqa: F401


def test_flow_module_imports():
    import src.flow  # noqa: F401


def test_flow_state_model_has_expected_defaults():
    from src.flow import BrowserAutomationFlowState

    state = BrowserAutomationFlowState()
    assert state.query == ""
    assert state.result == ""


def test_stagehand_browser_tool_is_registered_as_a_crewai_tool():
    from src.flow import stagehand_browser_tool

    # crewai wraps @tool-decorated functions in a BaseTool subclass exposing
    # `.name`; assert the wrapping happened rather than pinning its exact type.
    assert hasattr(stagehand_browser_tool, "name")
