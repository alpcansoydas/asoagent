import pytest

from asoagent.storage import get_storage
from asoagent.tools.storage_tools import itunes_ranking_history, save_report


@pytest.mark.asyncio
async def test_save_report_writes_via_storage():
    result = await save_report.ainvoke(
        {"feature": "keyword_research", "key": "fitness apps", "content": {"keywords": ["run"]}}
    )
    assert "Report saved to" in result

    # confirm it actually landed on disk via the same storage backend
    reports_dir = get_storage().reports_dir  # type: ignore[attr-defined]
    saved_files = list((reports_dir / "fitness-apps").glob("*.json"))
    assert len(saved_files) == 1


@pytest.mark.asyncio
async def test_itunes_ranking_history_reads_snapshots():
    storage = get_storage()
    storage.append_snapshot("rankings", "123/fitness", {"position": 5})
    storage.append_snapshot("rankings", "123/fitness", {"position": 3})

    result = await itunes_ranking_history.ainvoke({"target_app_id": 123, "term": "fitness"})

    assert result == [{"position": 5}, {"position": 3}]
