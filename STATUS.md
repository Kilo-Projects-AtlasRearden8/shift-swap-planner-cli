# STATUS

## What was built

A local-first Python CLI for healthcare and shift workers to plan and track shift swaps. Each swap records: shift, day, swap partner, status (pending/confirmed/declined), and notes. Data is stored in a local JSON file (`~/.local/share/shift-swap-planner/swaps.json` by default, overridable with `--storage-file` or `SHIFT_SWAP_STORAGE_FILE`). Swaps can be listed, filtered by status, updated, removed, and exported to JSON or CSV. No accounts, no API keys, no network access.

## Files

- `idea.md` — product idea and verdict (VERDICT: BUILD).
- `README.md` — usage instructions with copy-paste commands, credits Asdale Dynamics, LLC.
- `LICENSE` — MIT License, copyright line exactly `Copyright (c) 2026 Asdale Dynamics, LLC`.
- `pyproject.toml` — project metadata and `shift-swap` console script entry point.
- `shift_swap/__init__.py` — package marker.
- `shift_swap/models.py` — `SwapEntry` dataclass with validation and JSON serialization.
- `shift_swap/storage.py` — local JSON load/save/next-id helpers.
- `shift_swap/cli.py` — argparse CLI: `add`, `list`, `status`, `remove`, `export`.
- `tests/test_entries.py` — 14 tests covering entry logic (CRUD, validation, filters, export, round-trip).
- `.gitignore` — excludes Python build and cache artifacts.
- `STATUS.md` — this file.

## How to run

```bash
# From the project folder
python3 -m pytest               # run the test suite
python3 -m shift_swap.cli --help

# Or install the console script
python3 -m venv .venv
source .venv/bin/activate
pip install .
shift-swap --help

# Record a swap
shift-swap add --shift "7pm-7am" --day Tuesday --partner Riley --notes "Cover for clinic"

# List swaps
shift-swap list
shift-swap list --status pending

# Update status
shift-swap status 1 --status confirmed

# Remove
shift-swap remove 1

# Export
shift-swap export --format json --output swaps.json
shift-swap export --format csv --output swaps.csv
```

## Verification results

- `python3 -m pytest`: **14 passed** (entry logic: add, list, status update, remove, export JSON/CSV, invalid-status rejection, status filter, ID sequencing, JSON round-trip, missing storage file).
- End-to-end CLI run: add swaps, list, update status, filter list, export JSON/CSV to a new directory, remove a swap — all behaved as expected.
- `pip install .` in an isolated, fresh venv succeeded; the `shift-swap` console script works (`add`, `list`, `--storage-file`).
- `python3 -m shift_swap.cli` works without installation.

## Known gaps

- No authentication or encryption; the storage file is plain JSON readable by any user on the machine (local-first by design).
- Storage path defaults to the user's local share directory; on systems without `~/.local/share` it is created automatically.
- Concurrency is not handled (single-user CLI tool by design).
- No medical advice is given; this is a scheduling aid only, consistent with Asdale Dynamics, LLC education-only healthcare scope.
