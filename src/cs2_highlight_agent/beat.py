from pathlib import Path
from typing import List, Optional


def fixed_bpm_beats(bpm: float, duration: float, offset: float = 0.0) -> List[float]:
    if bpm <= 0:
        raise ValueError("BPM must be greater than 0")

    step = 60.0 / bpm
    beats: List[float] = []
    current = offset
    while current <= duration + step:
        if current >= 0:
            beats.append(round(current, 4))
        current += step
    return beats


def detect_beats(bgm: Path, duration: float, bpm: Optional[float] = None) -> List[float]:
    if bpm:
        return fixed_bpm_beats(bpm, duration)

    try:
        import librosa  # type: ignore
    except ImportError:
        return fixed_bpm_beats(120, duration)

    y, sr = librosa.load(str(bgm), mono=True)
    _, frames = librosa.beat.beat_track(y=y, sr=sr, units="frames")
    beats = librosa.frames_to_time(frames, sr=sr)
    filtered = [float(beat) for beat in beats if 0 <= beat <= duration + 8]
    return filtered or fixed_bpm_beats(120, duration)
