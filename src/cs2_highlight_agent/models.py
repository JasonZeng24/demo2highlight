from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass(frozen=True)
class Event:
    time: float
    player: str
    type: str
    raw: Dict[str, Any]

    @property
    def headshot(self) -> bool:
        return bool(self.raw.get("headshot", False))

    @property
    def clutch(self) -> bool:
        return bool(self.raw.get("clutch", False))


@dataclass(frozen=True)
class Clip:
    event: Event
    source_start: float
    duration: float
    impact_at: float
    score: float
    beat_time: Optional[float]

    @property
    def source_end(self) -> float:
        return self.source_start + self.duration

    @property
    def impact_offset(self) -> float:
        return self.event.time - self.source_start
