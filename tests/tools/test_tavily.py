import pytest

from asoagent.tools.web.tavily import get_tavily_web_search_tool


@pytest.fixture(autouse=True)
def _fake_tavily_key(monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", "test-key")


def test_get_tavily_web_search_tool_naming():
    tool = get_tavily_web_search_tool(max_results=3)
    assert tool.name == "tavily_web_search"
    assert "market/competitor context" in tool.description
    assert tool.max_results == 3


@pytest.mark.asyncio
async def test_tavily_web_search_invokes_underlying_api(monkeypatch):
    from langchain_tavily._utilities import TavilySearchAPIWrapper

    fake_response = {
        "query": "best fitness apps",
        "results": [
            {
                "title": "Top fitness apps 2026",
                "url": "https://example.com/fitness",
                "content": "A roundup of fitness apps...",
                "score": 0.9,
                "raw_content": None,
            }
        ],
        "response_time": 0.5,
    }

    def fake_raw_results(self, query, **kwargs):
        return fake_response

    async def fake_raw_results_async(self, query, **kwargs):
        return fake_response

    monkeypatch.setattr(TavilySearchAPIWrapper, "raw_results", fake_raw_results)
    monkeypatch.setattr(TavilySearchAPIWrapper, "raw_results_async", fake_raw_results_async)

    tool = get_tavily_web_search_tool()
    result = await tool.ainvoke({"query": "best fitness apps"})

    assert result["query"] == "best fitness apps"
    assert result["results"][0]["title"] == "Top fitness apps 2026"
