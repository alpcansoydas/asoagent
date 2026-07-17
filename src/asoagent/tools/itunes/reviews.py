from __future__ import annotations

from typing import Any

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from asoagent.tools.itunes.client import REVIEWS_URL_TEMPLATE, get_json


class ItunesReviewsInput(BaseModel):
    app_id: int = Field(..., description="Numeric App Store trackId of the app.")
    country: str = Field("us", description="Two-letter App Store storefront country code.")
    page: int = Field(1, ge=1, le=10, description="RSS feed page (1-10, ~50 reviews per page).")


def _entry_text(field: dict[str, Any] | None) -> str | None:
    if not field:
        return None
    return field.get("label")


def _trim_review(entry: dict[str, Any]) -> dict[str, Any]:
    return {
        "author": _entry_text(entry.get("author", {}).get("name")),
        "rating": _entry_text(entry.get("im:rating")),
        "app_version": _entry_text(entry.get("im:version")),
        "title": _entry_text(entry.get("title")),
        "content": _entry_text(entry.get("content")),
        "updated": _entry_text(entry.get("updated")),
        "vote_count": _entry_text(entry.get("im:voteCount")),
    }


@tool("itunes_app_reviews_rss", args_schema=ItunesReviewsInput)
async def itunes_app_reviews_rss(
    app_id: int, country: str = "us", page: int = 1
) -> list[dict[str, Any]]:
    """Fetch recent App Store customer reviews for an app via Apple's RSS feed.

    Returns up to 50 reviews per page (max 10 pages = 500 most recent reviews total).
    Use for review/rating sentiment analysis — common complaints, feature requests, etc.
    """
    url = REVIEWS_URL_TEMPLATE.format(country=country, app_id=app_id, page=page)
    data = await get_json(url)
    entries = data.get("feed", {}).get("entry", [])
    # The first entry is the app's own metadata (no im:rating) when the feed is non-empty;
    # filter to entries that actually carry a rating.
    return [_trim_review(e) for e in entries if "im:rating" in e]
