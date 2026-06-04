from typing import Iterable, List, Optional

from .models import Clip, Event


def score_event(event: Event) -> float:
    score = 10.0
    if event.headshot:
        score += 3.0
    if event.clutch:
        score += 5.0
    if event.raw.get("noscope"):
        score += 2.0
    if event.raw.get("wallbang"):
        score += 2.0
    return score


def choose_beat(
    beats: List[float],
    output_cursor: float,
    min_pre_roll: float,
    max_pre_roll: float,
) -> Optional[float]:
    earliest = output_cursor + min_pre_roll
    latest = output_cursor + max_pre_roll
    for beat in beats:
        if earliest <= beat <= latest:
            return beat
    return None


def plan_clips(
    events: Iterable[Event],
    beats: List[float],
    target_duration: float,
    min_pre_roll: float = 1.0,
    default_pre_roll: float = 2.0,
    max_pre_roll: float = 3.5,
    post_roll: float = 1.4,
    min_gap: float = 0.25,
) -> List[Clip]:
    candidates = [event for event in events if event.type == "kill"]
    candidates.sort(key=lambda event: (event.time, -score_event(event)))

    clips: List[Clip] = []
    output_cursor = 0.0
    last_source_end = -1.0

    for event in candidates:
        if output_cursor >= target_duration:
            break

        beat = choose_beat(beats, output_cursor, min_pre_roll, max_pre_roll)
        pre_roll = (beat - output_cursor) if beat is not None else default_pre_roll
        duration = pre_roll + post_roll

        if output_cursor + duration > target_duration:
            duration = target_duration - output_cursor
            if duration <= min_pre_roll:
                break

        source_start = max(0.0, event.time - pre_roll)
        if source_start < last_source_end + min_gap:
            continue

        clip = Clip(
            event=event,
            source_start=source_start,
            duration=duration,
            impact_at=output_cursor + pre_roll,
            score=score_event(event),
            beat_time=beat,
        )
        clips.append(clip)
        output_cursor += duration
        last_source_end = clip.source_end

    return clips
