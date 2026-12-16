"""Tests for shift swap entry logic."""

from __future__ import annotations

import json
import csv
import io
from pathlib import Path

import pytest

from shift_swap.models import SwapEntry, VALID_STATUSES
from shift_swap.storage import load_entries, save_entries, next_id, storage_path
import shift_swap.cli as cli


@pytest.fixture
def tmp_storage(tmp_path, monkeypatch):
    """Point storage at a temp file and reset argv-dependent env."""
    file_path = tmp_path / "swaps.json"
    monkeypatch.setenv("SHIFT_SWAP_STORAGE_FILE", str(file_path))
    return file_path


def test_add_entry_persists(tmp_storage):
    entries = load_entries()
    entry = SwapEntry(id=next_id(entries), shift="7pm-7am", day="Tuesday", partner="Riley", status="pending", notes="Cover for clinic")
    entries.append(entry)
    save_entries(entries)

    loaded = load_entries()
    assert len(loaded) == 1
    assert loaded[0].shift == "7pm-7am"
    assert loaded[0].day == "Tuesday"
    assert loaded[0].partner == "Riley"
    assert loaded[0].status == "pending"
    assert loaded[0].notes == "Cover for clinic"
    assert loaded[0].id == 1


def test_next_id_gaps_and_max(tmp_storage):
    entries = [
        SwapEntry(id=1, shift="7am-7pm", day="Monday", partner="Alex"),
        SwapEntry(id=5, shift="7pm-7am", day="Wednesday", partner="Jamie"),
    ]
    assert next_id(entries) == 6
    assert next_id([]) == 1


def test_invalid_status_rejected():
    with pytest.raises(ValueError):
        SwapEntry(shift="7am-7pm", day="Monday", partner="Alex", status="maybe")


def test_valid_statuses():
    assert VALID_STATUSES == ("pending", "confirmed", "declined")
    for status in VALID_STATUSES:
        entry = SwapEntry(shift="7am-7pm", day="Monday", partner="Alex", status=status)
        assert entry.status == status


def test_add_cli_sets_default_status(tmp_storage, monkeypatch):
    monkeypatch.setattr(cli.sys, "argv", ["shift-swap", "add", "--shift", "7am-7pm", "--day", "Monday", "--partner", "Alex"])
    assert cli.main() == 0
    entries = load_entries()
    assert len(entries) == 1
    assert entries[0].status == "pending"
    assert entries[0].id == 1


def test_list_status_filter(tmp_storage, monkeypatch):
    entries = load_entries()
    entries.append(SwapEntry(id=1, shift="7am-7pm", day="Monday", partner="Alex", status="confirmed"))
    entries.append(SwapEntry(id=2, shift="7pm-7am", day="Tuesday", partner="Riley", status="declined"))
    save_entries(entries)

    monkeypatch.setattr(cli.sys, "argv", ["shift-swap", "list", "--status", "confirmed"])
    assert cli.main() == 0
    loaded = load_entries()
    confirmed = [e for e in loaded if e.status == "confirmed"]
    assert len(confirmed) == 1
    assert confirmed[0].partner == "Alex"


def test_status_update(tmp_storage, monkeypatch):
    entries = load_entries()
    entries.append(SwapEntry(id=1, shift="7am-7pm", day="Monday", partner="Alex", status="pending"))
    save_entries(entries)

    monkeypatch.setattr(cli.sys, "argv", ["shift-swap", "status", "1", "--status", "confirmed"])
    assert cli.main() == 0

    updated = load_entries()
    assert updated[0].status == "confirmed"


def test_status_update_missing_id(tmp_storage, monkeypatch):
    monkeypatch.setattr(cli.sys, "argv", ["shift-swap", "status", "99", "--status", "confirmed"])
    assert cli.main() != 0


def test_remove(tmp_storage, monkeypatch):
    entries = load_entries()
    entries.append(SwapEntry(id=1, shift="7am-7pm", day="Monday", partner="Alex"))
    entries.append(SwapEntry(id=2, shift="7pm-7am", day="Tuesday", partner="Riley"))
    save_entries(entries)

    monkeypatch.setattr(cli.sys, "argv", ["shift-swap", "remove", "1"])
    assert cli.main() == 0

    remaining = load_entries()
    assert len(remaining) == 1
    assert remaining[0].id == 2


def test_remove_missing_id(tmp_storage, monkeypatch):
    monkeypatch.setattr(cli.sys, "argv", ["shift-swap", "remove", "5"])
    assert cli.main() != 0


def test_export_json(tmp_storage, monkeypatch):
    out_path = tmp_storage.parent / "export.json"
    entries = load_entries()
    entries.append(SwapEntry(id=1, shift="7am-7pm", day="Monday", partner="Alex", status="confirmed", notes="n/a"))
    save_entries(entries)

    monkeypatch.setattr(cli.sys, "argv", ["shift-swap", "export", "--format", "json", "--output", str(out_path)])
    assert cli.main() == 0

    data = json.loads(out_path.read_text(encoding="utf-8"))
    assert len(data) == 1
    assert data[0]["partner"] == "Alex"
    assert data[0]["notes"] == "n/a"


def test_export_csv(tmp_storage, monkeypatch):
    out_path = tmp_storage.parent / "export.csv"
    entries = load_entries()
    entries.append(SwapEntry(id=1, shift="7am-7pm", day="Monday", partner="Alex", status="pending"))
    save_entries(entries)

    monkeypatch.setattr(cli.sys, "argv", ["shift-swap", "export", "--format", "csv", "--output", str(out_path)])
    assert cli.main() == 0

    text = out_path.read_text(encoding="utf-8")
    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)
    assert len(rows) == 1
    assert rows[0]["shift"] == "7am-7pm"
    assert rows[0]["day"] == "Monday"


def test_storage_file_missing_returns_empty(tmp_path, monkeypatch):
    missing = tmp_path / "does-not-exist.json"
    monkeypatch.setenv("SHIFT_SWAP_STORAGE_FILE", str(missing))
    assert load_entries() == []


def test_entry_to_dict_roundtrip():
    entry = SwapEntry(id=3, shift="7pm-7am", day="Friday", partner="Casey", status="declined", notes="next month")
    data = entry.to_dict()
    assert data["id"] == 3
    restored = SwapEntry.from_dict(data)
    assert restored == entry
    assert restored.partner == "Casey"
