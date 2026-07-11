from src import config


def test_load_config_defaults(monkeypatch):
    for var in [
        "PLANNER_MODEL",
        "AUTOMATION_MODEL",
        "RESPONSE_MODEL",
        "STAGEHAND_MODEL",
        "FALLBACK_URL",
        "OPENAI_API_KEY",
        "MODEL_API_KEY",
    ]:
        monkeypatch.delenv(var, raising=False)

    cfg = config.load_config()
    assert cfg.planner_model == config.DEFAULT_PLANNER_MODEL
    assert cfg.automation_model == config.DEFAULT_AUTOMATION_MODEL
    assert cfg.response_model == config.DEFAULT_RESPONSE_MODEL
    assert cfg.stagehand_model == config.DEFAULT_STAGEHAND_MODEL
    assert cfg.fallback_url == config.DEFAULT_FALLBACK_URL
    assert cfg.openai_api_key is None
    assert cfg.model_api_key is None


def test_load_config_env_overrides(monkeypatch):
    monkeypatch.setenv("PLANNER_MODEL", "openai/gpt-4o-mini")
    monkeypatch.setenv("FALLBACK_URL", "https://example.com")
    cfg = config.load_config()
    assert cfg.planner_model == "openai/gpt-4o-mini"
    assert cfg.fallback_url == "https://example.com"


def test_model_api_key_falls_back_to_openai_api_key(monkeypatch):
    monkeypatch.delenv("MODEL_API_KEY", raising=False)
    monkeypatch.setenv("OPENAI_API_KEY", "sk-openai-456")
    cfg = config.load_config()
    assert cfg.model_api_key == "sk-openai-456"


def test_model_api_key_prefers_its_own_var(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-openai-456")
    monkeypatch.setenv("MODEL_API_KEY", "sk-model-789")
    cfg = config.load_config()
    assert cfg.model_api_key == "sk-model-789"
