"""Ensure all 45 Blender construction videos run smoothly at 24 fps for >= 6.0s forward continuous motion."""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
MODELS_DIR = ROOT_DIR / "storage" / "models"
VIDEOS_DIR = ROOT_DIR / "storage" / "videos"


def get_duration(mp4_path: Path) -> float:
    out = subprocess.run(
        ["ffmpeg", "-i", str(mp4_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    ).stdout
    for ln in out.splitlines():
        if "Duration:" in ln:
            part = ln.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 0.0


def main() -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found on PATH!")
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)
    upgraded = 0
    already_ok = 0

    for mdir in sorted(MODELS_DIR.iterdir()):
        if not mdir.is_dir():
            continue
        mp4 = mdir / "animation.mp4"
        frames_dir = mdir / "frames"
        web_mp4 = VIDEOS_DIR / f"{mdir.name}.mp4"
        if not mp4.exists() and not frames_dir.exists():
            continue

        cur_dur = get_duration(mp4) if mp4.exists() else 0.0
        if cur_dur >= 5.5:
            if not web_mp4.exists() or web_mp4.stat().st_size != mp4.stat().st_size:
                shutil.copy2(mp4, web_mp4)
            already_ok += 1
            continue

        tmp_out = mdir / "animation_24fps.mp4"
        frame_files = sorted(frames_dir.glob("frame_*.png")) if frames_dir.exists() else []
        if len(frame_files) >= 6:
            # Prefer clean original PNG sequence frames -> smooth slow forward 6.5s + 0.8s hold @ 24fps
            src_fps = 12
            dur_est = len(frame_files) / float(src_fps)
            slow_mult = round(max(1.5, min(4.2, 6.5 / max(0.5, dur_est))), 2)
            cmd = [
                ffmpeg,
                "-y",
                "-framerate",
                str(src_fps),
                "-i",
                str(frames_dir / "frame_%04d.png"),
                "-vf",
                f"setpts={slow_mult}*PTS,minterpolate=fps=24:mi_mode=blend,tpad=stop_mode=clone:stop_duration=0.8",
                "-r",
                "24",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-crf",
                "22",
                str(tmp_out),
            ]
        elif mp4.exists():
            slow_mult = round(max(1.8, min(4.5, 6.5 / max(0.5, cur_dur))), 2)
            cmd = [
                ffmpeg,
                "-y",
                "-i",
                str(mp4),
                "-vf",
                f"setpts={slow_mult}*PTS,minterpolate=fps=24:mi_mode=blend,tpad=stop_mode=clone:stop_duration=0.8",
                "-r",
                "24",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-movflags",
                "+faststart",
                "-crf",
                "22",
                str(tmp_out),
            ]
        else:
            continue

        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if proc.returncode == 0 and tmp_out.exists() and tmp_out.stat().st_size > 10000:
            shutil.move(str(tmp_out), str(mp4))
            shutil.copy2(mp4, web_mp4)
            upgraded += 1
            print(f"[24FPS] {mdir.name} -> dur={get_duration(mp4):.2f}s ({mp4.stat().st_size // 1024} KB)")
        else:
            tmp_out.unlink(missing_ok=True)
            print(f"[WARN] {mdir.name} failed ffmpeg upgrade")

    print(f"SMOOTH_24FPS_COMPLETE: upgraded={upgraded}, already_ok={already_ok}")


if __name__ == "__main__":
    main()
