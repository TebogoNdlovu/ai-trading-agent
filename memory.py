"""Local JSON signal history; stores analysis records, not secrets."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from config import settings


class SignalMemory:
    def __init__(self, path: Path | None = None) -> None:
        self.path = path or settings.history_file
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            return []

    def save(self, market: str, snapshot: dict[str, Any], signal: dict[str, Any]) -> dict[str, Any]:
        record = {
            "created_at": datetime.now(timezone.utc).isoformat(),
            "market": market,
            "snapshot": snapshot,
            "signal": signal,
        }
        records = self.load()
        records.append(record)
        # Keep the file bounded for a simple local-first starter project.
        self.path.write_text(
            json.dumps(records[-2000:], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return record
