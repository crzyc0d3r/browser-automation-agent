from src.automation_plan import AutomationPlan, resolve_website_url


def test_resolve_website_url_passes_through_valid_url():
    assert resolve_website_url("https://example.com") == "https://example.com"


def test_resolve_website_url_strips_whitespace():
    assert resolve_website_url("  https://example.com  ") == "https://example.com"


def test_resolve_website_url_falls_back_on_empty_or_placeholder_values():
    fallback = "https://www.google.com"
    for bad in [None, "", "   ", "none", "NULL", "n/a", "N/A"]:
        assert resolve_website_url(bad, fallback) == fallback


def test_resolve_website_url_custom_fallback():
    assert resolve_website_url(None, fallback="https://example.org") == "https://example.org"


def test_automation_plan_round_trips_fields():
    plan = AutomationPlan(
        task_description="Find the top contributor",
        website_url="https://github.com/browserbase/stagehand",
    )
    assert plan.task_description == "Find the top contributor"
    assert plan.website_url == "https://github.com/browserbase/stagehand"


def test_automation_plan_requires_both_fields():
    try:
        AutomationPlan(task_description="only one field")
    except Exception:
        pass
    else:
        raise AssertionError("expected validation error when website_url is missing")
