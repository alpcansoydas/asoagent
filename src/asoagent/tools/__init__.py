from langchain_core.tools import BaseTool

from asoagent.tools.itunes.lookup import itunes_lookup_app
from asoagent.tools.itunes.ranking import itunes_check_ranking
from asoagent.tools.itunes.reviews import itunes_app_reviews_rss
from asoagent.tools.itunes.search import itunes_search_apps
from asoagent.tools.mcp.loader import load_mcp_tools
from asoagent.tools.storage_tools import itunes_ranking_history, save_report
from asoagent.tools.web.tavily import get_tavily_web_search_tool

__all__ = ["get_tools"]


async def get_tools() -> list[BaseTool]:
    """The agent's full toolbelt: static tools plus any MCP-sourced tools.

    Builds the Tavily tool lazily (rather than at import time) so importing this
    module doesn't require TAVILY_API_KEY to already be set.
    """
    static_tools: list[BaseTool] = [
        itunes_search_apps,
        itunes_lookup_app,
        itunes_app_reviews_rss,
        itunes_check_ranking,
        itunes_ranking_history,
        save_report,
        get_tavily_web_search_tool(),
    ]
    return [*static_tools, *await load_mcp_tools()]
