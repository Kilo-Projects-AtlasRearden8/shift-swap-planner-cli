# Shift Swap Planner CLI

A tiny, local-first command-line tool for healthcare and shift workers to plan and track shift swaps. Record the shift, day, swap partner, status, and notes for each swap, all stored in a local JSON file. No accounts, no API keys, no network — your data stays on your machine.

Built and maintained by **Asdale Dynamics, LLC** (Indiana). Part of a line of practical, beginner-friendly local-first tools.

## The problem

Nurses, EMTs, factory workers, retail staff, and other rotating-shift workers usually track shift swaps in group chats or paper notebooks. There is no single record, no per-swap status (pending / confirmed / declined), and nothing to export for a manager or payroll. This tool fixes that with a minimal CLI and local JSON storage.

## Usage

Install from the project folder:

```bash
pip install .
```

Record a new shift swap:

```bash
shift-swap add --shift "7pm-7am" --day "Tuesday" --partner "Riley" --notes "Cover for clinic"
```

List all recorded swaps:

```bash
shift-swap list
```

List only pending swaps:

```bash
shift-swap list --status pending
```

Update a swap's status (id comes from `list`):

```bash
shift-swap status 1 --status confirmed
```

Remove a swap:

```bash
shift-swap remove 1
```

Export all swaps to JSON:

```bash
shift-swap export --format json --output swaps.json
```

Export to CSV (opens in Excel, Google Sheets, etc.):

```bash
shift-swap export --format csv --output swaps.csv
```

Use a custom storage file (useful for testing or multiple jobs):

```bash
shift-swap --storage-file /tmp/my-swaps.json add --shift "7am-7pm" --day "Monday" --partner "Alex"
```

## Commands

| Command | Purpose |
|---------|---------|
| `add` | Record a new shift swap (shift, day, partner, status, notes). |
| `list` | Show all swaps, optionally filtered by `--status`. |
| `status` | Change a swap's status to pending, confirmed, or declined. |
| `remove` | Delete a swap by id. |
| `export` | Write all swaps to a JSON or CSV file. |

Status values: `pending`, `confirmed`, `declined`. New swaps default to `pending`.

## Storage

Swaps are stored as JSON in `~/.local/share/shift-swap-planner/swaps.json` by default. You can override the location with the `--storage-file` flag or the `SHIFT_SWAP_STORAGE_FILE` environment variable. The file is plain JSON you can inspect or back up yourself.

## Running tests

```bash
python -m pytest
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

Credit: Built by Asdale Dynamics, LLC. Learn more at dylanasdale.github.io.
