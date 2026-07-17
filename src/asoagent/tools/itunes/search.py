from __future__ import annotations

from typing import Any

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from asoagent.tools.itunes.client import SEARCH_URL, get_json

_ENTITY_MAP = {
    "iphone": "software",
    "ipad": "iPadSoftware",
    "desktop": "desktopSoftware",
}


class ItunesSearchInput(BaseModel):
    term: str = Field(..., description="Search term / keyword to look up on the App Store.")
    country: str = Field("us", description="Two-letter App Store storefront country code.")
    limit: int = Field(25, ge=1, le=200, description="Max number of results (1-200).")
    device: str = Field(
        "iphone", description="Which app entity to search: 'iphone', 'ipad', or 'desktop'."
    )


def _trim_app(raw: dict[str, Any], rank_position: int) -> dict[str, Any]:
    return {
        "rank_position": rank_position,
        "trackId": raw.get("trackId"),
        "bundleId": raw.get("bundleId"),
        "trackName": raw.get("trackName"),
        "artistName": raw.get("artistName"),
        "primaryGenreName": raw.get("primaryGenreName"),
        "averageUserRating": raw.get("averageUserRating"),
        "userRatingCount": raw.get("userRatingCount"),
        "price": raw.get("price"),
        "formattedPrice": raw.get("formattedPrice"),
        "releaseDate": raw.get("releaseDate"),
        "currentVersionReleaseDate": raw.get("currentVersionReleaseDate"),
        "version": raw.get("version"),
        "trackViewUrl": raw.get("trackViewUrl"),
    }


@tool("itunes_search_apps", args_schema=ItunesSearchInput)
async def itunes_search_apps(
    term: str, country: str = "us", limit: int = 25, device: str = "iphone"
) -> list[dict[str, Any]]:
    """Search the Apple App Store for apps matching a term/keyword.

    Returns a ranked list of matching apps (rank_position 0 = top result), useful for
    keyword research (who ranks for a term), competitor discovery, and ranking checks.
    Does NOT return search volume — Apple does not expose keyword demand data.
    """
    entity = _ENTITY_MAP.get(device, "software")
    data = await get_json(
        SEARCH_URL,
        {"term": term, "country": country, "entity": entity, "limit": limit},
    )
    results = data.get("results", [])
    return [_trim_app(app, i) for i, app in enumerate(results)]
