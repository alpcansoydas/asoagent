import pytest

from asoagent.tools.itunes.search import itunes_search_apps

SAMPLE_RESULT = {
    "trackId": 284882215,
    "bundleId": "com.facebook.Facebook",
    "trackName": "Facebook",
    "artistName": "Meta Platforms, Inc.",
    "primaryGenreName": "Social Networking",
    "averageUserRating": 4.5,
    "userRatingCount": 27235163,
    "price": 0.0,
    "formattedPrice": "Free",
    "releaseDate": "2019-02-05T00:24:11Z",
    "currentVersionReleaseDate": "2024-01-01T00:00:00Z",
    "version": "570.0.0",
    "trackViewUrl": "https://apps.apple.com/us/app/facebook/id284882215",
}


@pytest.mark.asyncio
async def test_itunes_search_apps_trims_and_ranks(httpx_mock):
    httpx_mock.add_response(
        url="https://itunes.apple.com/search?term=social&country=us&entity=software&limit=25",
        json={"resultCount": 1, "results": [SAMPLE_RESULT]},
    )

    result = await itunes_search_apps.ainvoke(
        {"term": "social", "country": "us", "limit": 25, "device": "iphone"}
    )

    assert result == [
        {
            "rank_position": 0,
            "trackId": 284882215,
            "bundleId": "com.facebook.Facebook",
            "trackName": "Facebook",
            "artistName": "Meta Platforms, Inc.",
            "primaryGenreName": "Social Networking",
            "averageUserRating": 4.5,
            "userRatingCount": 27235163,
            "price": 0.0,
            "formattedPrice": "Free",
            "releaseDate": "2019-02-05T00:24:11Z",
            "currentVersionReleaseDate": "2024-01-01T00:00:00Z",
            "version": "570.0.0",
            "trackViewUrl": "https://apps.apple.com/us/app/facebook/id284882215",
        }
    ]


@pytest.mark.asyncio
async def test_itunes_search_apps_empty_results(httpx_mock):
    httpx_mock.add_response(
        url="https://itunes.apple.com/search?term=zzzznoresults&country=us&entity=software&limit=25",
        json={"resultCount": 0, "results": []},
    )

    result = await itunes_search_apps.ainvoke(
        {"term": "zzzznoresults", "country": "us", "limit": 25, "device": "iphone"}
    )

    assert result == []
