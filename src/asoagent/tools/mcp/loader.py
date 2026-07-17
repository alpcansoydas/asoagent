"""Extension point for MCP-sourced tools.

No MCP servers are wired up yet. Once needed, implement this with
langchain-mcp-adapters (MultiServerMCPClient(...).get_tools()) and return the
result — tools/__init__.py:get_tools() already concatenates it onto the
static toolbelt, so this is additive and requires no redesign elsewhere.
"""

from __future__ import annotations

from langchain_core.tools import BaseTool


async def load_mcp_tools() -> list[BaseTool]:
    return []
