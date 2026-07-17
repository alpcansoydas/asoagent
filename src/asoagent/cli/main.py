from __future__ import annotations

import asyncio
from typing import Any

import typer
from langchain_core.messages import AIMessage
from langgraph.checkpoint.memory import InMemorySaver

from asoagent.config import get_settings
from asoagent.graph.builder import build_graph

app = typer.Typer(help="asoagent — an ASO research agent for the Apple App Store.")

_COUNTRY_OPTION = typer.Option(
    None, "--country", "-c", help="App Store storefront (default: config)."
)


def _default_country() -> str:
    return get_settings().asoagent_default_country


async def _run_once(prompt: str, country: str) -> str:
    graph = await build_graph()
    result = await graph.ainvoke(
        {"messages": [{"role": "user", "content": prompt}], "country": country}
    )
    final = result["messages"][-1]
    content = final.content if isinstance(final, AIMessage) else final.content
    return content if isinstance(content, str) else str(content)


def _run(prompt: str, country: str | None) -> None:
    country = country or _default_country()
    answer = asyncio.run(_run_once(prompt, country))
    typer.echo(answer)


@app.command()
def keywords(topic: str, country: str | None = _COUNTRY_OPTION) -> None:
    """Keyword research/recommendation for an app niche or topic."""
    _run(
        f"Do keyword research for this app niche/topic: '{topic}'. Recommend a list of "
        "candidate keywords with a competition assessment for each (do not invent search volume).",
        country,
    )


@app.command()
def competitors(app_name: str, country: str | None = _COUNTRY_OPTION) -> None:
    """Competitor analysis for an app (by name, bundle id, or App Store id)."""
    _run(
        f"Find and analyze the top competitors for this app: '{app_name}'. Compare ratings, "
        "rating counts, update cadence, and positioning.",
        country,
    )


@app.command()
def optimize(app_name: str, country: str | None = _COUNTRY_OPTION) -> None:
    """Suggest optimized title/subtitle/keyword-field metadata for an app."""
    _run(
        f"Suggest optimized App Store title, subtitle, and keyword field for: '{app_name}'. "
        "Respect Apple's field-length constraints exactly and show your character/byte counts.",
        country,
    )


@app.command()
def reviews(app_name: str, country: str | None = _COUNTRY_OPTION) -> None:
    """Analyze recent reviews for an app: sentiment, complaints, feature requests."""
    _run(
        f"Analyze recent App Store reviews for: '{app_name}'. Summarize sentiment, common "
        "complaints, and feature requests.",
        country,
    )


@app.command()
def rank(term: str, app_name: str, country: str | None = _COUNTRY_OPTION) -> None:
    """Check an app's current search-result ranking for a keyword."""
    _run(
        f"Check the current App Store search ranking of '{app_name}' for the keyword '{term}'.",
        country,
    )


@app.command()
def chat(country: str | None = _COUNTRY_OPTION) -> None:
    """Start an interactive chat session with the agent (type 'exit' to quit)."""
    country = country or _default_country()

    async def _repl() -> None:
        checkpointer = InMemorySaver()
        graph = await build_graph(checkpointer=checkpointer)
        config: dict[str, Any] = {"configurable": {"thread_id": "cli-session"}}
        typer.echo("asoagent chat — type 'exit' to quit.")
        while True:
            try:
                user_input = typer.prompt("you")
            except (EOFError, KeyboardInterrupt):
                break
            if user_input.strip().lower() in {"exit", "quit"}:
                break
            agent_input: dict[str, Any] = {
                "messages": [{"role": "user", "content": user_input}],
                "country": country,
            }
            result = await graph.ainvoke(agent_input, config=config)  # type: ignore[call-overload]
            typer.echo(f"agent: {result['messages'][-1].content}")

    asyncio.run(_repl())


if __name__ == "__main__":
    app()
