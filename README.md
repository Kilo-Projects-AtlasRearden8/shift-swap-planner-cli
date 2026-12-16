# Shift Swap Planner CLI

A tiny, local-first command-line tool for healthcare and shift workers to plan and track shift swaps. Record the shift, day, swap partner, status, and notes for each swap. Everything is saved to a local JSON file on your machine — no accounts, no API keys, no network required.

Built and maintained by **Asdale Dynamics, LLC** (Indiana). Plain English, step by step, never condescending.

## Who this is for

Nurses, EMTs, factory workers, retail staff, and anyone else who trades shifts with coworkers. If you currently track swaps in a group chat or a paper notebook, this tool gives you one searchable place to keep shift, day, partner, status, and notes — plus a way to export the record for your manager or payroll.

## The problem

Today, most shift workers plan swaps over WhatsApp, iMessage, SMS, or paper. That works until it doesn't: details get lost, there's no status (pending / confirmed / declined), and there's nothing to show a manager when it's time to get paid or get the schedule fixed.

## Usage

You need Python 3.9 or newer.

### Install

If you already have Python, create a virtual environment and install:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

On Windows, activate with:

```powershell
.venv\Scripts\activate
```

If you prefer not to use a virtual environment, you can also run the tool directly from this folder:

```bash
python3 -m shift_swap.cli --help
```

### Record your first swap

```bash
shift-swap add --shift "7pm-7am" --day "Tuesday" --partner "Riley" --notes "Cover for clinic"
```

You should see:

```
Added swap #1: 7pm-7am on Tuesday with Riley (pending).
```

### List your swaps

```bash
shift-swap list
```

Only see pending swaps:

```bash
shift-swap list --status pending
```

### Update a swap's status

The number comes from `shift-swap list`:

```bash
shift-swap status 1 --status confirmed
```

### Remove a swap

```bash
shift-swap remove 1
```

### Export your swaps

To JSON (good for backups and other tools):

```bash
shift-swap export --format json --output swaps.json
```

To CSV (opens in Excel, Google Sheets, or Numbers):

```bash
shift-swap export --format csv --output swaps.csv
```

### Use a different storage file

By default swaps are saved to `~/.local/share/shift-swap-planner/swaps.json`. Use a different file (handy for testing or a second job):

```bash
shift-swap --storage-file /tmp/my-swaps.json add --shift "7am-7pm" --day "Monday" --partner "Alex"
```

## Commands at a glance

| Command | What it does |
|---------|--------------|
| `add` | Record a new shift swap. |
| `list` | Show all swaps, optionally filtered by `--status`. |
| `status` | Change a swap's status (pending, confirmed, or declined). |
| `remove` | Delete a swap by its ID number. |
| `export` | Write all swaps to a JSON or CSV file. |

Status values: `pending`, `confirmed`, `declined`. Every new swap starts as `pending`.

## Where your data lives

Swaps are stored as plain JSON in `~/.local/share/shift-swap-planner/swaps.json` by default. You can open that file in any text editor, back it up, or move it yourself. Use `--storage-file` to put it somewhere else.

What the file looks like:

```json
[
  {
    "id": 1,
    "shift": "7pm-7am",
    "day": "Tuesday",
    "partner": "Riley",
    "status": "confirmed",
    "notes": "Cover for clinic",
    "created_at": "2026-12-16T17:23:01.656964+00:00"
  }
]
```

## Run the tests

```bash
python3 -m pytest
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

Credit: Built by Asdale Dynamics, LLC. Learn more at dylanasdale.github.io.
