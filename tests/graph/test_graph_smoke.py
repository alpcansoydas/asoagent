from typing import Any

import pytest
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from asoagent.graph import builder as builder_module


class _FakeChatModel(BaseChatModel):
    """Minimal BaseChatModel double: supports bind_tools (no-op) and returns a
    canned final answer with no tool calls, so the ReAct loop terminates immediately."""

    def bind_tools(self, tools: Any, **kwargs: Any) -> "_FakeChatModel":
        return self

    def _generate(
        self, messages: list[BaseMessage], stop=None, run_manager=None, **kwargs
    ) -> ChatResult:
        return ChatResult(
            generations=[ChatGeneration(message=AIMessage(content="fake final answer"))]
        )

    @property
    def _llm_type(self) -> str:
        return "fake-chat-model"


@pytest.mark.asyncio
async def test_build_graph_compiles_and_invokes(monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", "test-key")
    monkeypatch.setattr(builder_module, "get_chat_model", lambda: _FakeChatModel())

    graph = await builder_module.build_graph()
    result = await graph.ainvoke(
        {"messages": [{"role": "user", "content": "hi"}], "country": "us", "session_id": None}
    )

    assert result["messages"][-1].content == "fake final answer"
