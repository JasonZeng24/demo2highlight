# CS2 Highlight Agent V1

V1 takes a CS2 demo or event timeline, a POV recording, and a BGM file, then builds a kill-focused montage where impact moments land on musical beats.

This version does not control CS2 or record demos yet. It can parse a `.dem`, but rendering the actual POV frames still needs CS2 running on Windows or Linux.

## Windows Quick Start

Use PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[demo,audio]"
winget install Gyan.FFmpeg
```

Restart PowerShell after installing ffmpeg.

Put your files in the project folder:

- `match.dem`
- `song.mp3`

Then run a demo-only dry plan:

```powershell
python -m cs2_highlight_agent `
  --demo match.dem `
  --bgm song.mp3 `
  --player "my_player" `
  --duration 60 `
  --bpm 140 `
  --dry-run
```

This verifies demo parsing and highlight planning. Full video output from only a `.dem` needs the next worker: automatic CS2 playback plus OBS recording.

For direct demo parsing:

```bash
python -m pip install -e ".[demo]"
```

For a dry run from only a demo:

```bash
python -m cs2_highlight_agent \
  --demo match.dem \
  --bgm song.mp3 \
  --player "my_player" \
  --duration 60 \
  --bpm 140 \
  --dry-run
```

For final rendering, V1 assumes you also have:

- a full POV video, for example `pov.mp4`
- a BGM file, for example `song.mp3`
- an event JSON file, for example `samples/events.json`

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
```

For automatic beat detection:

```bash
python -m pip install -e ".[audio]"
```

For video export, install `ffmpeg` so both `ffmpeg` and `ffprobe` are available in your terminal.

## Run A Dry Plan

```bash
python -m cs2_highlight_agent \
  --video pov.mp4 \
  --bgm song.mp3 \
  --events samples/events.json \
  --player "my_player" \
  --duration 60 \
  --bpm 140 \
  --dry-run
```

## Render

```bash
python -m cs2_highlight_agent \
  --video pov.mp4 \
  --bgm song.mp3 \
  --events samples/events.json \
  --player "my_player" \
  --duration 60 \
  --bpm 140 \
  --output out/highlight.mp4
```

## Event Format

Use seconds when you already know event times:

```json
{
  "events": [
    {
      "time": 42.6,
      "player": "my_player",
      "type": "kill",
      "victim": "enemy_1",
      "weapon": "ak47",
      "headshot": true
    }
  ]
}
```

Or use demo ticks:

```json
{
  "tickrate": 64,
  "events": [
    {
      "tick": 123456,
      "player": "my_player",
      "type": "kill",
      "headshot": false
    }
  ]
}
```

## Roadmap

- V1: cut a montage from a provided full POV recording
- V2: auto-record a full target POV from a demo
- V3: jump demo ticks and record only selected highlight windows
