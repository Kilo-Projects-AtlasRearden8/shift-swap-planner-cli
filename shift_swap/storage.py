"""Local JSON storage for shift swap entries."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Optional

from shift_swap.models import SwapEntry

DEFAULT_STORAGE_DIR = Path.home() / ".local" / "share" / "shift-swap-planner"
DEFAULT_STORAGE_FILE = DEFAULT_STORAGE_DIR / "swaps.json"


def storage_path() -> Path:
    """Return the storage file path, honoring SHIFT_SWAP_STORAGE_FILE for tests."""
    override = os.environ.get("SHIFT_SWAP_STORAGE_FILE")
    return Path(override) if override else DEFAULT_STORAGE_FILE


def load_entries(path: Optional[Path] = None) -> list[SwapEntry]:
    """Load all swap entries from the JSON storage file.

    Returns an empty list when the file is missing or empty.
    """
    file_path = path if path is not None else storage_path()
    if not file_path.exists():
        return []
    text = file_path.read_text(encoding="utf-8").strip()
    if not text:
        return []
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Corrupt storage file {file_path}: {exc}") from exc
    if not isinstance(data, list):
        raise ValueError(f"Corrupt storage file {file_path}: expected a JSON list")
    return [SwapEntry.from_dict(item) for item in data]


def save_entries(entries: list[SwapEntry], path: Optional[Path] = None) -> None:
    """Persist all swap entries to the JSON storage file."""
    file_path = path if path is not None else storage_path()
    file_path.parent.mkdir(parents=True, exist_ok=True)
    payload = [entry.to_dict() for entry in entries]
    file_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def next_id(entries: list[SwapEntry]) -> int:
    """Return the next stable identifier for a new entry."""
    if not entries:
        return 1
    return max((entry.id or 0) for entry in entries) + 1
