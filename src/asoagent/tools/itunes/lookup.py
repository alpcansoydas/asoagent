from __future__ import annotations

from typing import Any

from langchain_core.tools import tool
from pydantic import BaseModel, Field, model_validator

from asoagent.tools.itunes.client import LOOKUP_URL, get_json


class ItunesLookupInput(BaseModel):
    app_id: int | None = Field(None, description="Numeric App Store trackId.")
    bundle_id: str | None = Field(
        None, description="Bundle identifier, e.g. 'com.facebook.Facebook'."
    )
    country: str = Field("us", description="Two-letter App Store storefront country code.")

    @model_validator(mode="after")
    def _require_one_id(self) -> ItunesLookupInput:
        if not self.app_id and not self.bundle_id:
            raise ValueError("Provide either app_id or bundle_id.")
        return self


def _full_app(raw: dict[str, Any]) -> dict[str, Any]:
    return {
        "trackId": raw.get("trackId"),
        "bundleId": raw.get("bundleId"),
        "trackName": raw.get("trackName"),
        "trackCensoredName": raw.get("trackCensoredName"),
        "artistName": raw.get("artistName"),
        "sellerName": raw.get("sellerName"),
        "description": raw.get("description"),
        "releaseNotes": raw.get("releaseNotes"),
        "genres": raw.get("genres"),
        "primaryGenreName": raw.get("primaryGenreName"),
        "averageUserRating": raw.get("averageUserRating"),
        "userRatingCount": raw.get("userRatingCount"),
        "averageUserRatingForCurrentVersion": raw.get("averageUserRatingForCurrentVersion"),
        "userRatingCountForCurrentVersion": raw.get("userRatingCountForCurrentVersion"),
        "version": raw.get("version"),
        "releaseDate": raw.get("releaseDate"),
        "currentVersionReleaseDate": raw.get("currentVersionReleaseDate"),
        "price": raw.get("price"),
        "formattedPrice": raw.get("formattedPrice"),
        "currency": raw.get("currency"),
        "contentAdvisoryRating": raw.get("contentAdvisoryRating"),
        "minimumOsVersion": raw.get("minimumOsVersion"),
        "languageCodesISO2A": raw.get("languageCodesISO2A"),
        "screenshotUrls": raw.get("screenshotUrls"),
        "artworkUrl512": raw.get("artworkUrl512"),
        "trackViewUrl": raw.get("trackViewUrl"),
    }


@tool("itunes_lookup_app", args_schema=ItunesLookupInput)
async def itunes_lookup_app(
    app_id: int | None = None, bundle_id: str | None = None, country: str = "us"
) -> dict[str, Any]:
    """Look up full App Store metadata for one app by trackId or bundleId.

    Note: Apple's API does NOT expose an app's subtitle or hidden keyword field —
    only trackName, description, genres, ratings, and version/release info are available.
    """
    params: dict[str, Any] = {"country": country}
    if app_id:
        params["id"] = app_id
    else:
        params["bundleId"] = bundle_id

    data = await get_json(LOOKUP_URL, params)
    results = data.get("results", [])
    if not results:
        return {"error": "No app found for the given id.", "app_id": app_id, "bundle_id": bundle_id}
    return _full_app(results[0])
