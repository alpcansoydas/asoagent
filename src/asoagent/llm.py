"""The single place a chat model provider is chosen.

No other module should import a provider-specific chat model class (e.g. ChatOpenAI)
directly — always go through get_chat_model() so swapping LLM_PROVIDER/LLM_MODEL
is a config change, not a code change.
"""

from __future__ import annotations

from langchain.chat_models import init_chat_model
from langchain_core.language_models.chat_models import BaseChatModel

from asoagent.config import get_settings


def get_chat_model() -> BaseChatModel:
    settings = get_settings()
    api_key = settings.openai_api_key if settings.llm_provider == "openai" else None
    return init_chat_model(
        model=settings.llm_model,
        model_provider=settings.llm_provider,
        temperature=settings.llm_temperature,
        api_key=api_key,
    )
