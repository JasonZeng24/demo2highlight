import json
import shutil
import subprocess
from pathlib import Path
from typing import List

from .models import Clip


def require_ffmpeg() -> None:
    missing = [name for name in ("ffmpeg", "ffprobe") if shutil.which(name) is None]
    if missing:
        joined = ", ".join(missing)
        raise RuntimeError(f"Missing required command(s): {joined}. Install ffmpeg before rendering.")


def probe_duration(path: Path) -> float:
    require_ffmpeg()
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    data = json.loads(result.stdout)
    return float(data["format"]["duration"])


def render(video: Path, bgm: Path, output: Path, clips: List[Clip]) -> None:
    require_ffmpeg()
    if not clips:
        raise RuntimeError("No clips to render.")

    workdir = output.parent / f".{output.stem}_clips"
    workdir.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)

    clip_paths: List[Path] = []
    for index, clip in enumerate(clips, start=1):
        clip_path = workdir / f"clip_{index:03d}.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-ss",
                f"{clip.source_start:.3f}",
                "-i",
                str(video),
                "-t",
                f"{clip.duration:.3f}",
                "-an",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "18",
                str(clip_path),
            ],
            check=True,
        )
        clip_paths.append(clip_path)

    concat_file = workdir / "concat.txt"
    concat_file.write_text(
        "".join(f"file '{path.resolve()}'\n" for path in clip_paths),
        encoding="utf-8",
    )

    total_duration = sum(clip.duration for clip in clips)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_file),
            "-i",
            str(bgm),
            "-t",
            f"{total_duration:.3f}",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-shortest",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            str(output),
        ],
        check=True,
    )
