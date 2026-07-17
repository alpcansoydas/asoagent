import pytest

from asoagent.storage import get_storage
from asoagent.tools.itunes.ranking import itunes_check_ranking


def _app(track_id: int) -> dict:
    return {"trackId": track_id, "trackName": f"App {track_id}"}


@pytest.mark.asyncio
async def test_itunes_check_ranking_found(httpx_mock):
    httpx_mock.add_response(
        url="https://itunes.apple.com/search?term=fitness&country=us&entity=software&limit=100",
        json={"results": [_app(1), _app(2), _app(284882215)]},
    )

    result = await itunes_check_ranking.ainvoke(
        {"term": "fitness", "target_app_id": 284882215, "country": "us", "limit": 100}
    )

    assert result["position"] == 2
    assert result["total_results"] == 3
    assert result["term"] == "fitness"
    assert "checked_at" in result

    history = get_storage().load_snapshots("rankings", "284882215/fitness")
    assert history == [result]


@pytest.mark.asyncio
async def test_itunes_check_ranking_not_found(httpx_mock):
    httpx_mock.add_response(
        url="https://itunes.apple.com/search?term=fitness&country=us&entity=software&limit=100",
        json={"results": [_app(1), _app(2)]},
    )

    result = await itunes_check_ranking.ainvoke(
        {"term": "fitness", "target_app_id": 999, "country": "us", "limit": 100}
    )

    assert result["position"] is None
