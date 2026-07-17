from __future__ import annotations

from pathlib import Path

from langchain.agents import create_agent
from langgraph.checkpoint.base import BaseCheckpointSaver
from langgraph.graph.state import CompiledStateGraph

from asoagent.graph.state import AgentState
from asoagent.llm import get_chat_model
from asoagent.tools import get_tools

_SYSTEM_PROMPT_PATH = Path(__file__).parent / "prompts" / "system.md"


def _load_system_prompt() -> str:
    return _SYSTEM_PROMPT_PATH.read_text(encoding="utf-8")


async def build_graph(checkpointer: BaseCheckpointSaver | None = None) -> CompiledStateGraph:
    """Build the compiled ASO agent graph. Shared by both the CLI and the FastAPI app."""
    model = get_chat_model()
    tools = await get_tools()
    return create_agent(
        model,
        tools,
        state_schema=AgentState,
        system_prompt=_load_system_prompt(),
        checkpointer=checkpointer,
    )
