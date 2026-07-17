from asoagent import llm
from asoagent.config import get_settings


def test_get_chat_model_uses_settings(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    monkeypatch.setenv("LLM_MODEL", "gpt-4o-mini")
    monkeypatch.setenv("LLM_TEMPERATURE", "0.1")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")

    captured = {}

    def fake_init_chat_model(**kwargs):
        captured.update(kwargs)
        return "fake-model"

    monkeypatch.setattr(llm, "init_chat_model", fake_init_chat_model)

    result = llm.get_chat_model()

    assert result == "fake-model"
    assert captured == {
        "model": "gpt-4o-mini",
        "model_provider": "openai",
        "temperature": 0.1,
        "api_key": "test-key",
    }
    get_settings.cache_clear()
