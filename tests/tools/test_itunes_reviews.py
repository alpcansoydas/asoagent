import pytest

from asoagent.tools.itunes.reviews import itunes_app_reviews_rss

APP_META_ENTRY = {
    "im:name": {"label": "Facebook"},
    "im:image": [],
}

REVIEW_ENTRY = {
    "author": {"name": {"label": "Cadychezem"}},
    "updated": {"label": "2026-07-16T06:26:25-07:00"},
    "im:rating": {"label": "1"},
    "im:version": {"label": "570.0.0"},
    "title": {"label": "Facebook dating"},
    "content": {"label": "So out of nowhere..."},
    "im:voteCount": {"label": "0"},
}


@pytest.mark.asyncio
async def test_itunes_app_reviews_rss_filters_non_review_entries(httpx_mock):
    httpx_mock.add_response(
        url="https://itunes.apple.com/us/rss/customerreviews/id=284882215/sortby=mostrecent/page=1/json",
        json={"feed": {"entry": [APP_META_ENTRY, REVIEW_ENTRY]}},
    )

    result = await itunes_app_reviews_rss.ainvoke(
        {"app_id": 284882215, "country": "us", "page": 1}
    )

    assert result == [
        {
            "author": "Cadychezem",
            "rating": "1",
            "app_version": "570.0.0",
            "title": "Facebook dating",
            "content": "So out of nowhere...",
            "updated": "2026-07-16T06:26:25-07:00",
            "vote_count": "0",
        }
    ]


@pytest.mark.asyncio
async def test_itunes_app_reviews_rss_empty_feed(httpx_mock):
    httpx_mock.add_response(
        url="https://itunes.apple.com/us/rss/customerreviews/id=1/sortby=mostrecent/page=1/json",
        json={"feed": {}},
    )

    result = await itunes_app_reviews_rss.ainvoke({"app_id": 1, "country": "us", "page": 1})

    assert result == []
