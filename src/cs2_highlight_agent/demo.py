from pathlib import Path
from typing import Any, Dict, List, Optional

from .models import Event


def _get(row: Dict[str, Any], *names: str, default: Any = None) -> Any:
    lowered = {key.lower(): value for key, value in row.items()}
    for name in names:
        if name in row:
            return row[name]
        value = lowered.get(name.lower())
        if value is not None:
            return value
    return default


def _matches_player(row: Dict[str, Any], player: Optional[str]) -> bool:
    if not player:
        return True

    player_value = str(player).lower()
    attacker_values = [
        _get(row, "attacker_name", "attackername"),
        _get(row, "attacker_steamid", "attackersteamid", "attacker_steam_id"),
        _get(row, "attacker"),
    ]
    return any(value is not None and str(value).lower() == player_value for value in attacker_values)


def _row_to_event(row: Dict[str, Any], tickrate: float) -> Event:
    tick = int(_get(row, "tick", default=0))
    attacker = _get(row, "attacker_name", "attackername", "attacker_steamid", "attacker", default="")
    victim = _get(row, "victim_name", "victimname", "user_name", "userid", default="")
    raw = {
        "tick": tick,
        "player": str(attacker),
        "type": "kill",
        "victim": str(victim),
        "weapon": _get(row, "weapon", default=""),
        "headshot": bool(_get(row, "headshot", "is_headshot", default=False)),
    }
    raw.update(row)
    return Event(time=tick / tickrate, player=str(attacker), type="kill", raw=raw)


def load_demo_kill_events(demo: Path, player: Optional[str] = None, tickrate: float = 64.0) -> List[Event]:
    try:
        from demoparser2 import DemoParser  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "Demo parsing needs demoparser2. Install it with: python -m pip install -e '.[demo]'"
        ) from exc

    parser = DemoParser(str(demo))
    parse_event = getattr(parser, "parse_event", None) or getattr(parser, "parse_events", None)
    if parse_event is None:
        raise RuntimeError("Installed demoparser2 does not expose parse_event/parse_events.")

    try:
        df = parse_event(
            "player_death",
            player=["attacker_name", "attacker_steamid", "victim_name", "user_name"],
            other=["total_rounds_played"],
        )
    except TypeError:
        df = parse_event("player_death")

    if hasattr(df, "to_dict"):
        try:
            rows = df.to_dict(orient="records")
        except TypeError:
            rows = df.to_dicts()
    else:
        rows = list(df)

    events = [_row_to_event(dict(row), tickrate) for row in rows if _matches_player(dict(row), player)]
    return sorted(events, key=lambda event: event.time)
