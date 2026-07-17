from __future__ import annotations

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.state import CompiledStateGraph

from asoagent.graph.builder import build_graph

_graph: CompiledStateGraph | None = None


async def init_graph() -> CompiledStateGraph:
    """Build the single shared graph instance. Call once from the app lifespan."""
    global _graph
    if _graph is None:
        _graph = await build_graph(checkpointer=InMemorySaver())
    return _graph


def get_graph() -> CompiledStateGraph:
    if _graph is None:
        raise RuntimeError("Graph not initialized — did the app lifespan run?")
    return _graph


def reset_graph() -> None:
    global _graph
    _graph = None
