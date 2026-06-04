import json
from pathlib import Path
from typing import List, Optional

from .models import Event


def load_events(path: Path, player: Optional[str] = None) -> List[Event]:
    data = json.loads(path.read_text(encoding="utf-8"))
    tickrate = float(data.get("tickrate", 64))
    raw_events = data["events"] if isinstance(data, dict) else data

    events: List[Event] = []
    for raw in raw_events:
        event_player = str(raw.get("player", ""))
        if player and event_player.lower() != player.lower():
            continue

        if "time" in raw:
            time = float(raw["time"])
        elif "tick" in raw:
            time = float(raw["tick"]) / tickrate
        else:
            raise ValueError(f"Event is missing 'time' or 'tick': {raw}")

        events.append(
            Event(
                time=time,
                player=event_player,
                type=str(raw.get("type", "kill")),
                raw=raw,
            )
        )

    return sorted(events, key=lambda event: event.time)
