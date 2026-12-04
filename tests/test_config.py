import pytest

from prompt_automation import config
from prompt_automation.config import ConfigError, Settings, load_settings


@pytest.fixture(autouse=True)
def isolate_env(monkeypatch):
    """Never read the developer's real .env during tests."""
    monkeypatch.setattr(config, "load_dotenv", lambda *a, **k: None)
    for name in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GEMINI_MODEL"):
        monkeypatch.delenv(name, raising=False)


def test_missing_key_raises():
    with pytest.raises(ConfigError):
        load_settings()


def test_placeholder_key_is_rejected(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "your_key_here")
    with pytest.raises(ConfigError):
        load_settings()


@pytest.mark.parametrize("bad", ['"abc123"', "abc 123", "'abc123'"])
def test_keys_with_quotes_or_spaces_are_rejected(monkeypatch, bad):
    monkeypatch.setenv("GEMINI_API_KEY", bad)
    with pytest.raises(ConfigError):
        load_settings()


def test_valid_key_and_default_model(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
    settings = load_settings()
    assert settings.api_key == "test-key-123"
    assert settings.model == config.DEFAULT_MODEL


def test_google_api_key_name_is_accepted(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key-123")
    assert load_settings().api_key == "test-key-123"


def test_model_can_be_overridden(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-123")
    monkeypatch.setenv("GEMINI_MODEL", "my-model")
    assert load_settings().model == "my-model"


def test_key_never_appears_in_repr():
    assert "secret-value" not in repr(Settings(api_key="secret-value"))
