from __future__ import annotations

from langchain_tavily import TavilySearch

from asoagent.config import get_settings


def get_tavily_web_search_tool(max_results: int = 5) -> TavilySearch:
    """Build the Tavily web search tool for competitor/market research beyond the App Store.

    Wraps langchain-tavily's TavilySearch rather than reimplementing it — it already
    returns {query, results: [{title, url, content, score, ...}], ...} in the shape
    LangGraph tool-calling expects.
    """
    settings = get_settings()
    return TavilySearch(
        name="tavily_web_search",
        description=(
            "Search the web for market/competitor context that the App Store itself "
            "doesn't expose: blog posts, forum/Reddit discussion, news, and reviews of "
            "a niche or competitor app. Input should be a search query."
        ),
        max_results=max_results,
        topic="general",
        tavily_api_key=settings.tavily_api_key,
    )
