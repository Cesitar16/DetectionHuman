from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class PresenceSnapshot:
    occupied: bool
    changed: bool
    status_text: str
    consecutive_positive_cycles: int
    seconds_since_last_person: float | None


class PresenceTracker:
    def __init__(self, confirm_frames: int, absence_seconds: float) -> None:
        if confirm_frames < 1:
            raise ValueError("confirm_frames must be >= 1")
        if absence_seconds < 0:
            raise ValueError("absence_seconds must be >= 0")

        self.confirm_frames = confirm_frames
        self.absence_seconds = absence_seconds
        self._occupied = False
        self._positive_cycles = 0
        self._last_person_seen_at: float | None = None

    def update(self, person_count: int, now: float) -> PresenceSnapshot:
        previous_state = self._occupied

        if person_count > 0:
            self._positive_cycles += 1
            self._last_person_seen_at = now
            if self._positive_cycles >= self.confirm_frames:
                self._occupied = True
        else:
            self._positive_cycles = 0
            if self._occupied and self._last_person_seen_at is not None:
                if now - self._last_person_seen_at >= self.absence_seconds:
                    self._occupied = False

        return self.snapshot(changed=previous_state != self._occupied, now=now)

    def snapshot(self, *, changed: bool = False, now: float | None = None) -> PresenceSnapshot:
        seconds_since_last_person: float | None = None
        if self._last_person_seen_at is not None and now is not None:
            seconds_since_last_person = max(0.0, now - self._last_person_seen_at)

        return PresenceSnapshot(
            occupied=self._occupied,
            changed=changed,
            status_text="SALA OCUPADA" if self._occupied else "SALA VACIA",
            consecutive_positive_cycles=self._positive_cycles,
            seconds_since_last_person=seconds_since_last_person,
        )
