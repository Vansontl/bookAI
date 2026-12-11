"""Avatar Renderer — FFmpeg Picture-in-Picture compositing onto Full HD Blender simulation MP4s."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from services.api.app.config import settings


def composite_avatar_pip_video(
    *,
    background_mp4: Path,
    avatar_mp4: Path,
    output_mp4: Path,
    subtitle_srt_or_vtt: Path | None = None,
    pip_width: int = 340,
) -> Path:
    """Composite TLU Avatar lecture video onto bottom-right PiP of Blender MP4."""
    ffmpeg_exe = shutil.which(settings.ffmpeg_executable or "ffmpeg") or shutil.which("ffmpeg") or "ffmpeg"
    output_mp4.parent.mkdir(parents=True, exist_ok=True)
    # Scale avatar PiP smoothly & overlay bottom-right with 28px margin
    fc = (
        f"[1:v]scale={pip_width}:-2[pip];"
        f"[0:v][pip]overlay=W-w-28:H-h-28:shortest=1[vout]"
    )
    cmd = [
        ffmpeg_exe,
        "-y",
        "-v", "error",
        "-stream_loop", "-1", "-i", str(background_mp4),
        "-i", str(avatar_mp4),
    ]
    if subtitle_srt_or_vtt and subtitle_srt_or_vtt.is_file():
        cmd += ["-i", str(subtitle_srt_or_vtt)]

    cmd += [
        "-filter_complex", fc,
        "-map", "[vout]",
        "-map", "1:a:0",
    ]
    if subtitle_srt_or_vtt and subtitle_srt_or_vtt.is_file():
        cmd += ["-map", "2:s:0", "-c:s", "mov_text", "-metadata:s:s:0", "language=vie"]

    cmd += [
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "128k",
        "-shortest",
        "-movflags", "+faststart",
        str(output_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=240)
    if proc.returncode != 0:
        raise RuntimeError(f"FFmpeg PiP composite failed: {proc.stderr[-600:]}")
    return output_mp4
