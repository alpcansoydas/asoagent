from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from asoagent.storage import get_storage
from asoagent.tools.itunes.client import SEARCH_URL, get_json


class ItunesCheckRankingInput(BaseModel):
    term: str = Field(..., description="Keyword/term to check ranking for.")
    target_app_id: int = Field(..., description="Numeric trackId of the app to find in results.")
    country: str = Field("us", description="Two-letter App Store storefront country code.")
    limit: int = Field(100, ge=1, le=200, description="How deep into results to search (1-200).")


@tool("itunes_check_ranking", args_schema=ItunesCheckRankingInput)
async def itunes_check_ranking(
    term: str, target_app_id: int, country: str = "us", limit: int = 100
) -> dict[str, Any]:
    """Check an app's search-result rank position for a given keyword.

    Searches the term and reports where target_app_id falls in the results
    (position 0 = top result, None = not found within `limit` results). Automatically
    appends the result to that app+term's ranking history (see itunes_ranking_history).
    """
    data = await get_json(
        SEARCH_URL, {"term": term, "country": country, "entity": "software", "limit": limit}
    )
    results = data.get("results", [])

    position: int | None = None
    for i, app in enumerate(results):
        if app.get("trackId") == target_app_id:
            position = i
            break

    snapshot = {
        "term": term,
        "target_app_id": target_app_id,
        "country": country,
        "position": position,
        "total_results": len(results),
        "checked_at": datetime.now(UTC).isoformat(),
    }
    get_storage().append_snapshot("rankings", f"{target_app_id}/{term}", snapshot)
    return snapshot
