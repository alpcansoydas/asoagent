from langchain.agents import AgentState as _BaseAgentState


class AgentState(_BaseAgentState):
    """Minimal agent state. Feature-specific data (keyword lists, competitor
    comparisons, etc.) lives in tool outputs / persisted reports, not here."""

    country: str
    session_id: str | None
