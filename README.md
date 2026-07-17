# asoagent

A [LangGraph](https://github.com/langchain-ai/langgraph)-based agent for App Store Optimization
(ASO) research on the Apple App Store: keyword research, competitor analysis, metadata/listing
optimization, review sentiment analysis, and keyword-ranking tracking.

It's a single ReAct-style agent with a shared toolbelt (Apple's public iTunes Search API, the
App Store customer-reviews RSS feed, and Tavily web search), exposed through both a CLI and a
FastAPI app so it can grow from a local tool into a hosted product later.

## Why this shape

- **No keyword search-volume data exists publicly for the App Store.** Apple doesn't expose it,
  unlike Google Keyword Planner. Keyword research here is *competition-based*: who currently
  ranks for a term, how strong are they (ratings, rating counts), not volume-based. The agent's
  system prompt is instructed never to invent volume numbers.
- **LLM provider is swappable.** Every model call goes through
  [`asoagent.llm.get_chat_model()`](src/asoagent/llm.py), which wraps LangChain's
  `init_chat_model`. Switching providers is an env var change (`LLM_PROVIDER`, `LLM_MODEL`), not
  a code change.
- **Storage is swappable.** Reports and ranking-history snapshots are written to local
  JSON/JSONL files under `./data/` via [`asoagent.storage.get_storage()`](src/asoagent/storage/__init__.py),
  behind a `StorageBackend` protocol. A future DB-backed implementation slots in without touching
  any tool or route code.
- **MCP is a stub, not a dependency.** [`asoagent/tools/mcp/loader.py`](src/asoagent/tools/mcp/loader.py)
  is a documented no-op extension point (`load_mcp_tools()`); wiring in
  `langchain-mcp-adapters` later is additive.

## Setup

Requires Python 3.11+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env   # then fill in OPENAI_API_KEY and TAVILY_API_KEY
```

> **macOS note:** if the installed `asoagent` command fails with
> `ModuleNotFoundError: No module named 'asoagent'` right after an editable install, it's a
> known interaction between hatchling's editable-install `.pth` file and macOS's `UF_HIDDEN`
> file flag colliding with Python 3.12's hardened `site.py` (which skips hidden `.pth` files).
> Fix it with:
> ```bash
> chflags nohidden .venv/lib/python*/site-packages/_editable_impl_asoagent.pth
> ```
> During development you can also sidestep this entirely by running
> `python -m asoagent.cli.main ...` instead of the `asoagent` console script.

## Usage

### CLI

```bash
asoagent keywords "meditation app"
asoagent competitors "Calm"
asoagent optimize "com.calm.calm"
asoagent reviews "Calm"
asoagent rank "meditation" "Calm"
asoagent chat   # interactive multi-turn session
```

Each command (except `chat`) is a thin wrapper that builds a prompt and runs it through the same
LangGraph agent as everything else — pass `--country`/`-c` to target a different App Store
storefront (default from `ASOAGENT_DEFAULT_COUNTRY`, `us` otherwise).

### API

```bash
asoagent-api   # or: uvicorn asoagent.api.main:app --reload
```

- `POST /chat` — `{"message": "...", "thread_id": "..."}` for open-ended multi-turn chat.
- `POST /keyword-research` — `{"topic": "..."}`
- `POST /competitor-analysis` — `{"app_name": "..."}`
- `POST /metadata-optimization` — `{"app_name": "..."}`
- `POST /review-analysis` — `{"app_name": "..."}`
- `POST /ranking-check` — `{"term": "...", "app_name": "..."}`
- `GET /health`

All routes share one graph instance built at startup (`asoagent/api/deps.py`).

## Tools

| Tool | Source | Notes |
|---|---|---|
| `itunes_search_apps` | iTunes Search API | Keyword → ranked list of matching apps. No volume data. |
| `itunes_lookup_app` | iTunes Lookup API | Full metadata by trackId/bundleId. No subtitle/keyword-field data (not public). |
| `itunes_app_reviews_rss` | App Store reviews RSS feed | Up to 500 most recent reviews. |
| `itunes_check_ranking` | Composes `itunes_search_apps` | Finds an app's position for a term; auto-saves a snapshot. |
| `itunes_ranking_history` | Local storage | Reads back the snapshot history for an app+term. |
| `tavily_web_search` | Tavily | Market/competitor context the App Store itself doesn't expose. |
| `save_report` | Local storage | Persists a finished finding under `./data/reports/`. |

All iTunes calls share one rate-limited (~20/min), short-TTL-cached HTTP client
([`asoagent/tools/itunes/client.py`](src/asoagent/tools/itunes/client.py)).

## Development

```bash
pytest              # unit tests (mocked HTTP, isolated tmp data dirs — no network/API keys needed)
ruff check .
mypy src/asoagent
```

## Roadmap

- MCP servers (e.g. a Google Play data source, or a paid ASO-data provider to fill the
  keyword-volume gap) via `tools/mcp/loader.py`.
- Keyword difficulty scoring and top-charts/category rank tracking.
- Swap local JSON/JSONL storage for a DB-backed `StorageBackend` implementation.

## License

MIT — see [LICENSE](LICENSE).
