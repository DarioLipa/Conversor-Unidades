"""Persistent recent-conversion history service."""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

from src.config import DATA_DIR


class HistoryService:
    """Stores and loads the latest conversion records in a JSON file."""

    MAX_FIELD_LENGTH = 120

    def __init__(self, path: Path | None = None, limit: int = 10) -> None:
        """Initialize the service with a target file and maximum item count."""
        self.path = path or DATA_DIR / "history.json"
        self.limit = limit
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> list[dict[str, Any]]:
        """Load history entries from disk."""
        if not self.path.exists():
            return []
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []
        if not isinstance(data, list):
            return []
        return [self._sanitize_entry(item) for item in data if isinstance(item, dict)][: self.limit]

    def add(self, entry: dict[str, Any]) -> list[dict[str, Any]]:
        """Add a new conversion entry and persist the trimmed history."""
        history = self.load()
        enriched = self._sanitize_entry({"timestamp": datetime.now().isoformat(timespec="seconds"), **entry})
        history.insert(0, enriched)
        trimmed = history[: self.limit]
        self._write_json_atomic(trimmed)
        return trimmed

    def clear(self) -> None:
        """Remove all history entries from disk."""
        self._write_json_atomic([])

    def _sanitize_entry(self, entry: dict[str, Any]) -> dict[str, str]:
        """Limit stored history fields to plain, bounded strings."""
        safe_entry: dict[str, str] = {}
        for key in ("timestamp", "category", "from", "to"):
            value = str(entry.get(key, ""))[: self.MAX_FIELD_LENGTH]
            safe_entry[key] = value.replace("\r", " ").replace("\n", " ")
        return safe_entry

    def _write_json_atomic(self, payload: list[dict[str, str]]) -> None:
        """Write JSON through a temporary file to avoid partial history writes."""
        encoded = json.dumps(payload, ensure_ascii=False, indent=2)
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=self.path.parent,
            delete=False,
            prefix=f".{self.path.name}.",
            suffix=".tmp",
        ) as tmp_file:
            tmp_file.write(encoded)
            tmp_path = Path(tmp_file.name)
        os.replace(tmp_path, self.path)
