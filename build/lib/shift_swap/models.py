"""Data model for shift swap entries."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

VALID_STATUSES = ("pending", "confirmed", "declined")


@dataclass
class SwapEntry:
    """A single planned shift swap.

    Fields:
        id: stable integer identifier assigned by storage.
        shift: the shift being swapped (e.g. "7pm-7am").
        day: the day of the shift (e.g. "Tuesday").
        partner: the coworker swapping with.
        status: one of "pending", "confirmed", "declined".
        notes: free-form notes about the swap.
        created_at: ISO-8601 timestamp when the entry was created.
    """

    shift: str
    day: str
    partner: str
    status: str = "pending"
    notes: str = ""
    id: int | None = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        self.shift = self.shift.strip()
        self.day = self.day.strip()
        self.partner = self.partner.strip()
        self.notes = self.notes.strip()
        if self.status not in VALID_STATUSES:
            raise ValueError(
                f"Invalid status {self.status!r}; must be one of {VALID_STATUSES}"
            )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "shift": self.shift,
            "day": self.day,
            "partner": self.partner,
            "status": self.status,
            "notes": self.notes,
            "created_at": self.created_at,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "SwapEntry":
        return cls(
            id=data.get("id"),
            shift=data["shift"],
            day=data["day"],
            partner=data["partner"],
            status=data.get("status", "pending"),
            notes=data.get("notes", ""),
            created_at=data.get("created_at", ""),
        )
