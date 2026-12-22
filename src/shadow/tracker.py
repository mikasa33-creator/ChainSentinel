from __future__ import annotations

import time
from dataclasses import dataclass

from src.core.models import PairEvent


@dataclass
class PendingRecheck:
    event: PairEvent
    due_timestamp: float


class RecheckQueue:
    """Antrean ringan untuk mengecek ulang pair yang LP-nya masih kosong saat rilis awal."""

    def __init__(self, delay_seconds: int = 30) -> None:
        self.delay_seconds = delay_seconds
        self._items: list[PendingRecheck] = []

    def schedule(self, event: PairEvent, now: float | None = None) -> None:
        base_time = time.time() if now is None else now
        self._items.append(
            PendingRecheck(event=event, due_timestamp=base_time + self.delay_seconds)
        )

    def pop_due(self, now: float | None = None) -> list[PairEvent]:
        current = time.time() if now is None else now
        due: list[PairEvent] = []
        remaining: list[PendingRecheck] = []
        for item in self._items:
            if item.due_timestamp <= current:
                due.append(item.event)
            else:
                remaining.append(item)
        self._items = remaining
        return due

    def __len__(self) -> int:
        return len(self._items)
