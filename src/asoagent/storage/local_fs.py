from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "-", value.strip().lower())
    return slug.strip("-") or "unknown"


class LocalFileStorage:
    """Filesystem-backed StorageBackend.

    Layout:
        {data_dir}/reports/{key}/{feature}_{timestamp}.json
        {data_dir}/snapshots/{kind}/{key}.jsonl   (append-only history)
    """

    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.reports_dir = self.data_dir / "reports"
        self.snapshots_dir = self.data_dir / "snapshots"

    def save_report(self, feature: str, key: str, data: dict[str, Any]) -> str:
        folder = self.reports_dir / slugify(key)
        folder.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
        path = folder / f"{slugify(feature)}_{timestamp}.json"
        path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        return str(path)

    def append_snapshot(self, kind: str, key: str, data: dict[str, Any]) -> None:
        folder = self.snapshots_dir / slugify(kind)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{slugify(key)}.jsonl"
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(data, default=str) + "\n")

    def load_snapshots(self, kind: str, key: str) -> list[dict[str, Any]]:
        path = self.snapshots_dir / slugify(kind) / f"{slugify(key)}.jsonl"
        if not path.exists():
            return []
        lines = path.read_text(encoding="utf-8").splitlines()
        return [json.loads(line) for line in lines if line.strip()]
