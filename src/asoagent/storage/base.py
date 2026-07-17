from __future__ import annotations

from typing import Any, Protocol


class StorageBackend(Protocol):
    """Interface for persisting agent outputs. Swap the filesystem implementation
    (local_fs.py) for a DB-backed one later without touching any caller."""

    def save_report(self, feature: str, key: str, data: dict[str, Any]) -> str:
        """Persist a one-off report (e.g. competitor analysis, metadata suggestions).

        Returns the path/identifier the report was written to.
        """
        ...

    def append_snapshot(self, kind: str, key: str, data: dict[str, Any]) -> None:
        """Append one timestamped record to a growing history (e.g. ranking checks)."""
        ...

    def load_snapshots(self, kind: str, key: str) -> list[dict[str, Any]]:
        """Load the full history previously written via append_snapshot."""
        ...
