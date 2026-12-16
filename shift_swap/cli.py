"""Command-line interface for the shift swap planner."""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path
from typing import Optional, Sequence

from shift_swap.models import SwapEntry, VALID_STATUSES
from shift_swap.storage import (
    DEFAULT_STORAGE_FILE,
    load_entries,
    next_id,
    save_entries,
    storage_path,
)

PROG_NAME = "shift-swap"


def _print_table(entries: list[SwapEntry]) -> None:
    if not entries:
        print("No shift swaps recorded.")
        return
    widths = {
        "id": max(2, max(len(str(e.id or "")) for e in entries)),
        "shift": max(5, max(len(e.shift) for e in entries)),
        "day": max(3, max(len(e.day) for e in entries)),
        "partner": max(7, max(len(e.partner) for e in entries)),
        "status": max(6, max(len(e.status) for e in entries)),
    }
    header = (
        f"{'ID':>{widths['id']}}  "
        f"{'Shift':<{widths['shift']}}  "
        f"{'Day':<{widths['day']}}  "
        f"{'Partner':<{widths['partner']}}  "
        f"{'Status':<{widths['status']}}"
    )
    print(header)
    print("-" * len(header))
    for entry in entries:
        print(
            f"{entry.id or '':>{widths['id']}}  "
            f"{entry.shift:<{widths['shift']}}  "
            f"{entry.day:<{widths['day']}}  "
            f"{entry.partner:<{widths['partner']}}  "
            f"{entry.status:<{widths['status']}}"
        )
    if any(e.notes for e in entries):
        print()
        print("Notes:")
        for entry in entries:
            if entry.notes:
                print(f"  #{entry.id}: {entry.notes}")


def cmd_add(args: argparse.Namespace) -> int:
    entries = load_entries()
    try:
        entry = SwapEntry(
            id=next_id(entries),
            shift=args.shift,
            day=args.day,
            partner=args.partner,
            status=args.status,
            notes=args.notes,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    entries.append(entry)
    save_entries(entries)
    print(f"Added swap #{entry.id}: {entry.shift} on {entry.day} with {entry.partner} ({entry.status}).")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    entries = load_entries()
    if args.status:
        entries = [e for e in entries if e.status == args.status]
    _print_table(entries)
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    entries = load_entries()
    match = next((e for e in entries if e.id == args.id), None)
    if match is None:
        print(f"Error: no swap with id {args.id}", file=sys.stderr)
        return 1
    match.status = args.status
    save_entries(entries)
    print(f"Swap #{match.id} status set to {match.status}.")
    return 0


def cmd_remove(args: argparse.Namespace) -> int:
    entries = load_entries()
    remaining = [e for e in entries if e.id != args.id]
    if len(remaining) == len(entries):
        print(f"Error: no swap with id {args.id}", file=sys.stderr)
        return 1
    save_entries(remaining)
    print(f"Removed swap #{args.id}.")
    return 0


def cmd_export(args: argparse.Namespace) -> int:
    entries = load_entries()
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if args.format == "json":
        output_path.write_text(json_dumps(entries), encoding="utf-8")
    else:  # csv
        with output_path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(
                handle,
                fieldnames=["id", "shift", "day", "partner", "status", "notes", "created_at"],
            )
            writer.writeheader()
            for entry in entries:
                writer.writerow(entry.to_dict())
    print(f"Exported {len(entries)} swap(s) to {output_path} ({args.format}).")
    return 0


def json_dumps(entries: list[SwapEntry]) -> str:
    return json.dumps([entry.to_dict() for entry in entries], indent=2) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog=PROG_NAME,
        description="Plan and track shift swaps locally with JSON storage.",
    )
    parser.add_argument(
        "--storage-file",
        default=None,
        help=f"Path to the JSON storage file (default: {DEFAULT_STORAGE_FILE}).",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Record a new shift swap.")
    add_parser.add_argument("--shift", required=True, help="The shift being swapped (e.g. 7pm-7am).")
    add_parser.add_argument("--day", required=True, help="The day of the shift (e.g. Tuesday).")
    add_parser.add_argument("--partner", required=True, help="The coworker swapping with.")
    add_parser.add_argument(
        "--status",
        choices=list(VALID_STATUSES),
        default="pending",
        help=f"Swap status (default: pending). One of {', '.join(VALID_STATUSES)}.",
    )
    add_parser.add_argument("--notes", default="", help="Free-form notes about the swap.")
    add_parser.set_defaults(func=cmd_add)

    list_parser = subparsers.add_parser("list", help="List recorded shift swaps.")
    list_parser.add_argument(
        "--status",
        choices=list(VALID_STATUSES),
        help="Filter swaps by status.",
    )
    list_parser.set_defaults(func=cmd_list)

    status_parser = subparsers.add_parser("status", help="Update the status of a swap.")
    status_parser.add_argument("id", type=int, help="The swap id to update.")
    status_parser.add_argument(
        "--status",
        choices=list(VALID_STATUSES),
        required=True,
        help=f"New status: {', '.join(VALID_STATUSES)}.",
    )
    status_parser.set_defaults(func=cmd_status)

    remove_parser = subparsers.add_parser("remove", help="Remove a recorded swap.")
    remove_parser.add_argument("id", type=int, help="The swap id to remove.")
    remove_parser.set_defaults(func=cmd_remove)

    export_parser = subparsers.add_parser("export", help="Export swaps to JSON or CSV.")
    export_parser.add_argument(
        "--format",
        choices=["json", "csv"],
        default="json",
        help="Export format (default: json).",
    )
    export_parser.add_argument(
        "--output",
        required=True,
        help="Output file path.",
    )
    export_parser.set_defaults(func=cmd_export)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.storage_file is not None:
        os.environ["SHIFT_SWAP_STORAGE_FILE"] = args.storage_file

    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
