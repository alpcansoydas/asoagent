import pytest

from asoagent.tools.itunes.lookup import itunes_lookup_app

SAMPLE_RESULT = {
    "trackId": 284882215,
    "bundleId": "com.facebook.Facebook",
    "trackName": "Facebook",
    "trackCensoredName": "Facebook",
    "artistName": "Meta Platforms, Inc.",
    "sellerName": "Meta Platforms, Inc.",
    "description": "Connect with friends...",
    "releaseNotes": "Bug fixes",
    "genres": ["Social Networking"],
    "primaryGenreName": "Social Networking",
    "averageUserRating": 4.5,
    "userRatingCount": 27235163,
    "averageUserRatingForCurrentVersion": 4.5,
    "userRatingCountForCurrentVersion": 100,
    "version": "570.0.0",
    "releaseDate": "2019-02-05T00:24:11Z",
    "currentVersionReleaseDate": "2024-01-01T00:00:00Z",
    "price": 0.0,
    "formattedPrice": "Free",
    "currency": "USD",
    "contentAdvisoryRating": "12+",
    "minimumOsVersion": "15.1",
    "languageCodesISO2A": ["EN"],
    "screenshotUrls": ["https://example.com/1.png"],
    "artworkUrl512": "https://example.com/icon.png",
    "trackViewUrl": "https://apps.apple.com/us/app/facebook/id284882215",
}


@pytest.mark.asyncio
async def test_itunes_lookup_by_app_id(httpx_mock):
    httpx_mock.add_response(
        url="https://itunes.apple.com/lookup?country=us&id=284882215",
        json={"resultCount": 1, "results": [SAMPLE_RESULT]},
    )

    result = await itunes_lookup_app.ainvoke({"app_id": 284882215, "country": "us"})

    assert result["trackId"] == 284882215
    assert result["bundleId"] == "com.facebook.Facebook"
    assert result["description"] == "Connect with friends..."


@pytest.mark.asyncio
async def test_itunes_lookup_not_found(httpx_mock):
    httpx_mock.add_response(
        url="https://itunes.apple.com/lookup?country=us&id=1",
        json={"resultCount": 0, "results": []},
    )

    result = await itunes_lookup_app.ainvoke({"app_id": 1, "country": "us"})

    assert "error" in result


def test_itunes_lookup_requires_an_id():
    from pydantic import ValidationError

    from asoagent.tools.itunes.lookup import ItunesLookupInput

    with pytest.raises(ValidationError):
        ItunesLookupInput(country="us")
