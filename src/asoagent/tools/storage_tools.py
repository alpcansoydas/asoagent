from __future__ import annotations

from typing import Any

from langchain_core.tools import tool
from pydantic import BaseModel, Field

from asoagent.storage import get_storage


class SaveReportInput(BaseModel):
    feature: str = Field(
        ...,
        description=(
            "Which capability this report is for: 'keyword_research', "
            "'competitor_analysis', 'metadata_optimization', or 'review_analysis'."
        ),
    )
    key: str = Field(..., description="App identifier or topic this report is about.")
    content: dict[str, Any] = Field(..., description="The structured findings to persist.")


@tool("save_report", args_schema=SaveReportInput)
def save_report(feature: str, key: str, content: dict[str, Any]) -> str:
    """Persist a finished research report to local storage.

    Call this once you have a complete answer for keyword research, competitor
    analysis, metadata optimization, or review analysis, so it is saved for later
    reference under the local data directory.
    """
    path = get_storage().save_report(feature, key, content)
    return f"Report saved to {path}"


class RankingHistoryInput(BaseModel):
    target_app_id: int = Field(..., description="Numeric trackId of the app.")
    term: str = Field(..., description="Keyword/term to load ranking history for.")


@tool("itunes_ranking_history", args_schema=RankingHistoryInput)
def itunes_ranking_history(target_app_id: int, term: str) -> list[dict[str, Any]]:
    """Load previously recorded ranking snapshots for an app+keyword pair.

    Each call to itunes_check_ranking automatically appends a snapshot; use this
    tool to see how a ranking has changed across past checks.
    """
    key = f"{target_app_id}/{term}"
    return get_storage().load_snapshots("rankings", key)
