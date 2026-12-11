"""Native-frame timing for the nine-stage cinematic pilot; standard library only."""
from __future__ import annotations
import math
import re
from pathlib import Path

TIMESTAMP = re.compile(r"(\d{2}):(\d{2}):(\d{2})\.(\d{3})")
FPS = 24

def seconds(value: str) -> float:
    m = TIMESTAMP.fullmatch(value.strip())
    if not m:
        raise ValueError(f"Invalid VTT timestamp: {value}")
    h, minute, sec, ms = map(int, m.groups())
    if minute >= 60 or sec >= 60:
        raise ValueError("Invalid VTT clock")
    return h * 3600 + minute * 60 + sec + ms / 1000

def read_stage_ends(vtt: str | Path, fps: int = FPS) -> list[int]:
    if fps <= 0:
        raise ValueError("FPS must be positive")
    ends = []
    previous = 0.0
    for line in Path(vtt).read_text(encoding="utf-8-sig").splitlines():
        if "-->" not in line:
            continue
        start, end = line.split("-->", 1)
        a = seconds(start)
        b = seconds(end.strip().split()[0])
        if abs(a - previous) > 0.02 or b <= a:
            raise ValueError("Stage cues must be continuous and increasing")
        ends.append(math.ceil(b * fps - 1e-9))
        previous = b
    if len(ends) != 9 or any(b <= a for a,b in zip([0] + ends[:-1], ends)):
        raise ValueError("Expected nine non-empty stage cues")
    return ends

def remap_base_frame(frame: int, ends: list[int]) -> int:
    """Map the legacy nine 20-frame blocks to actual narrated stage intervals."""
    if len(ends) != 9 or not 1 <= frame <= 180:
        raise ValueError("Invalid stage mapping")
    index, offset = divmod(frame - 1, 20)
    start = 1 if index == 0 else ends[index - 1] + 1
    end = ends[index]
    if end < start:
        raise ValueError("Empty stage interval")
    return start + round((end - start) * offset / 19)

def stage_start(ends: list[int], index: int) -> int:
    return 1 if index == 0 else ends[index - 1] + 1
