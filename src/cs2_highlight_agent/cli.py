import argparse
import json
import math
from pathlib import Path
from typing import Any, List

from .beat import detect_beats
from .demo import load_demo_kill_events
from .events import load_events
from .ffmpeg import render
from .models import Clip
from .planner import plan_clips


def sanitize_json(value: Any) -> Any:
    if isinstance(value, float) and math.isnan(value):
        return None
    if isinstance(value, dict):
        return {key: sanitize_json(item) for key, item in value.items()}
    if isinstance(value, list):
        return [sanitize_json(item) for item in value]
    return value


def clip_to_dict(clip: Clip) -> dict:
    return {
        "source_start": round(clip.source_start, 3),
        "source_end": round(clip.source_end, 3),
        "duration": round(clip.duration, 3),
        "event_time": round(clip.event.time, 3),
        "impact_at": round(clip.impact_at, 3),
        "beat_time": None if clip.beat_time is None else round(clip.beat_time, 3),
        "score": clip.score,
        "player": clip.event.player,
        "type": clip.event.type,
        "headshot": clip.event.headshot,
        "raw": sanitize_json(clip.event.raw),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Build a beat-synced CS2 POV highlight montage.")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--events", type=Path, help="Event JSON file.")
    source.add_argument("--demo", type=Path, help="CS2 .dem file. Requires the demo extra.")
    parser.add_argument("--video", type=Path, help="Full POV recording, or auto-recorded output in a future worker.")
    parser.add_argument("--bgm", required=True, type=Path, help="BGM audio file.")
    parser.add_argument("--player", help="Filter events to this player name.")
    parser.add_argument("--tickrate", type=float, default=64.0, help="Demo tickrate used when parsing --demo.")
    parser.add_argument("--duration", type=float, default=60.0, help="Target montage duration in seconds.")
    parser.add_argument("--bpm", type=float, help="Use fixed BPM instead of automatic beat detection.")
    parser.add_argument("--output", type=Path, default=Path("out/highlight.mp4"), help="Output mp4 path.")
    parser.add_argument("--plan-output", type=Path, help="Write the clip plan as JSON.")
    parser.add_argument("--dry-run", action="store_true", help="Only print the clip plan.")
    return parser


def main(argv: List[str] = None) -> None:
    args = build_parser().parse_args(argv)

    if args.demo:
        events = load_demo_kill_events(args.demo, player=args.player, tickrate=args.tickrate)
    else:
        events = load_events(args.events, player=args.player)
    beats = detect_beats(args.bgm, duration=args.duration, bpm=args.bpm)
    clips = plan_clips(events, beats=beats, target_duration=args.duration)
    plan = {
        "video": None if args.video is None else str(args.video),
        "demo": None if args.demo is None else str(args.demo),
        "bgm": str(args.bgm),
        "duration": args.duration,
        "clip_count": len(clips),
        "clips": [clip_to_dict(clip) for clip in clips],
    }

    plan_json = json.dumps(plan, ensure_ascii=False, indent=2)
    if args.plan_output:
        args.plan_output.parent.mkdir(parents=True, exist_ok=True)
        args.plan_output.write_text(plan_json + "\n", encoding="utf-8")
    print(plan_json)

    if not args.dry_run:
        if args.video is None:
            raise RuntimeError("Rendering still needs a POV video. Demo-only rendering requires a CS2 recording worker.")
        render(args.video, args.bgm, args.output, clips)
        print(f"Rendered {args.output}")
