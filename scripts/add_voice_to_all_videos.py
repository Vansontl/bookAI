"""Add synchronized Vietnamese Piper TTS voice narration + VTT/SRT subtitles to all simulation MP4s."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from services.api.app.database import SessionLocal, init_db
from services.api.app.models import AnimationClip, Simulation, SimulationManifest
from services.avatar_runtime.lipsync_provider import measure_av_sync, write_vtt_file
from services.avatar_runtime.tts_adapter import synthesize_avatar_speech


def _clean_step_title(title: str, idx: int) -> str:
    t = re.sub(r"^(?:Bước\s*\d+|B\d+|\d+\.)\s*[:\.\-]?\s*", "", (title or "").strip(), flags=re.I)
    return t or f"Giai đoạn {idx}"


def _build_stage_scripts(sim: Simulation, nar_txt_path: Path) -> list[tuple[int, str, str]]:
    """Return list of `(stage_idx, caption_line, voice_text)` grounded in Simulation.steps_json."""
    steps = sim.steps_json or []
    stages: list[tuple[int, str, str]] = []
    if steps:
        for i, st in enumerate(steps, start=1):
            raw_title = _clean_step_title(str(st.get("title") or ""), i)
            purpose = str(st.get("purpose") or "").strip().rstrip(".")
            if i == 1:
                # Include brief simulation topic prefix at stage 1 for immediate clarity
                short_topic = re.sub(r"^Chương\s+\d+(?:\s*\([^)]+\))?\s*:\s*", "", sim.title).strip()
                voice = f"{short_topic}. Bước 1: {raw_title}." + (f" {purpose}." if purpose else "")
            else:
                voice = f"Bước {i}: {raw_title}." + (f" {purpose}." if purpose else "")
            caption = f"Bước {i}: {raw_title}" + (f" — {purpose}" if purpose else "")
            stages.append((i, caption, voice))
        return stages

    if nar_txt_path.is_file():
        lines = [ln.strip() for ln in nar_txt_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        for i, ln in enumerate(lines, start=1):
            clean = re.sub(r"^\[[^\]]+\]\s*", "", ln).strip()
            stages.append((i, clean, clean))
    if not stages:
        desc = (sim.description or sim.title).strip()
        stages.append((1, sim.title, desc))
    return stages


def _write_srt(chunks: list[dict[str, Any]], out_path: Path) -> None:
    lines: list[str] = []
    for idx_c, c in enumerate(chunks, start=1):
        def _srt_t(sec: float) -> str:
            ms = int(round((sec - int(sec)) * 1000))
            if ms >= 1000:
                sec += 1
                ms -= 1000
            return f"{int(sec//3600):02d}:{int((sec%3600)//60):02d}:{int(sec%60):02d},{ms:03d}"
        lines.extend([str(idx_c), f"{_srt_t(c['start_sec'])} --> {_srt_t(c['end_sec'])}", c["text"], ""])
    out_path.write_text("\n".join(lines), encoding="utf-8")


def _probe_video_duration(ffprobe_exe: str, path: Path) -> float:
    out = subprocess.check_output(
        [ffprobe_exe, "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        text=True,
    ).strip()
    return float(out or 0.0)


def process_simulation(
    sim: Simulation,
    db,
    ffmpeg_exe: str,
    ffprobe_exe: str,
    backup_dir: Path,
) -> dict[str, Any]:
    stem = Path(sim.video_url).stem if sim.video_url else sim.slug
    video_out = ROOT_DIR / "storage" / "videos" / f"{stem}.mp4"
    vtt_out = ROOT_DIR / "storage" / "videos" / f"{stem}.vtt"
    srt_out = ROOT_DIR / "storage" / "videos" / f"{stem}.srt"
    model_dir = ROOT_DIR / "storage" / "models" / stem
    model_dir.mkdir(parents=True, exist_ok=True)
    nar_txt = model_dir / "narration.txt"

    silent_base = backup_dir / f"{stem}.mp4"
    if not silent_base.is_file():
        if not video_out.is_file():
            return {"slug": sim.slug, "stem": stem, "status": "missing_source"}
        # Extract clean video-only stream into gitignored backup folder for idempotency
        subprocess.run(
            [ffmpeg_exe, "-y", "-v", "error", "-i", str(video_out), "-an", "-c:v", "copy", str(silent_base)],
            check=True,
        )

    src_dur = max(1.0, _probe_video_duration(ffprobe_exe, silent_base))
    stages = _build_stage_scripts(sim, nar_txt)
    n_stages = len(stages)

    with tempfile.TemporaryDirectory() as tmpd:
        tmp = Path(tmpd)
        wav_entries: list[tuple[Path, float]] = []
        stage_durs: list[float] = []
        vtt_chunks: list[dict[str, Any]] = []
        nar_lines: list[str] = []
        cur_t = 0.0

        for idx, caption, voice_txt in stages:
            tts = synthesize_avatar_speech(voice_txt, rate=1.0)
            speech_dur = float(tts["duration_sec"])
            pad_sec = 0.40
            seg_dur = round(speech_dur + pad_sec, 4)
            wav_entries.append((Path(tts["wav_path"]), pad_sec))
            stage_durs.append(seg_dur)
            vtt_chunks.append({"index": idx - 1, "text": caption, "start_sec": cur_t, "end_sec": cur_t + seg_dur})
            nar_lines.append(f"[{cur_t:.2f}s - {cur_t + seg_dur:.2f}s] {caption}")
            cur_t += seg_dur

        # Filtergraph: split decoded video into N equal time slices, retime each to match speech segment + 24fps
        filter_parts: list[str] = [f"[0:v]split={n_stages}" + "".join(f"[vin{i}]" for i in range(n_stages)) + ";"]
        slice_len = src_dur / n_stages
        for i, seg_dur in enumerate(stage_durs):
            s_t = i * slice_len
            e_t = src_dur if i == n_stages - 1 else (i + 1) * slice_len
            pts_factor = max(0.2, seg_dur / max(0.25, e_t - s_t))
            filter_parts.append(
                f"[vin{i}]trim=start={s_t:.4f}:end={e_t:.4f},setpts={pts_factor:.6f}*(PTS-STARTPTS),fps=24[vseg{i}];"
            )
        filter_parts.append("".join(f"[vseg{i}]" for i in range(n_stages)) + f"concat=n={n_stages}:v=1:a=0[vout];")

        # Audio filtergraph concatenating N padded Piper WAVs in exact order
        for i, (_, pad) in enumerate(wav_entries):
            filter_parts.append(f"[{i + 1}:a]apad=pad_dur={pad:.4f}[a{i}];")
        filter_parts.append("".join(f"[a{i}]" for i in range(n_stages)) + f"concat=n={n_stages}:v=0:a=1[aout]")

        # Write VTT & SRT before muxing mov_text subtitle stream
        write_vtt_file(vtt_chunks, vtt_out)
        _write_srt(vtt_chunks, srt_out)
        (model_dir / "captions.vtt").write_text(vtt_out.read_text(encoding="utf-8"), encoding="utf-8")
        (model_dir / "captions.srt").write_text(srt_out.read_text(encoding="utf-8"), encoding="utf-8")
        nar_txt.write_text("\n".join(nar_lines) + "\n", encoding="utf-8")

        mux_tmp = tmp / f"{stem}_mux.mp4"
        cmd = [ffmpeg_exe, "-y", "-v", "error", "-i", str(silent_base)]
        for wp, _ in wav_entries:
            cmd += ["-i", str(wp)]
        cmd += ["-i", str(srt_out)]
        sub_idx = n_stages + 1
        cmd += [
            "-filter_complex", "".join(filter_parts),
            "-map", "[vout]",
            "-map", "[aout]",
            "-map", f"{sub_idx}:s:0",
            "-c:v", "libx264", "-preset", "fast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "96k",
            "-c:s", "mov_text", "-metadata:s:s:0", "language=vie",
            "-shortest", "-movflags", "+faststart",
            str(mux_tmp),
        ]
        subprocess.run(cmd, check=True)
        shutil.copy2(mux_tmp, video_out)
        shutil.copy2(mux_tmp, model_dir / "animation.mp4")

    # Update DB Simulation & SimulationManifest + AnimationClips timestamps
    sim.captions_vtt_url = f"/storage/videos/{stem}.vtt"
    sm = db.query(SimulationManifest).filter(SimulationManifest.simulation_id == sim.id).first()
    if sm:
        sm.subtitle_vtt_url = f"/storage/videos/{stem}.vtt"
        sm.audit_notes = (
            f"Video Blender 960x540 @ 24fps + Thuyết minh Piper tiếng Việt {n_stages} giai đoạn + phụ đề VTT/SRT."
        )
        clips = (
            db.query(AnimationClip)
            .filter(AnimationClip.simulation_manifest_id == sm.id)
            .order_by(AnimationClip.stage_index)
            .all()
        )
        for idx_c, c in enumerate(clips):
            if idx_c < len(vtt_chunks):
                c.start_sec = round(vtt_chunks[idx_c]["start_sec"], 3)
                c.end_sec = round(vtt_chunks[idx_c]["end_sec"], 3)
    db.commit()

    sync = measure_av_sync(video_out)
    return {
        "slug": sim.slug,
        "stem": stem,
        "stages": n_stages,
        "duration_sec": sync.get("video_duration_sec"),
        "start_offset_ms": sync.get("start_offset_ms"),
        "duration_delta_ms": sync.get("duration_delta_ms"),
        "has_audio": sync.get("audio_codec") == "aac",
        "size_bytes": video_out.stat().st_size,
        "ok": bool(sync.get("ok")),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="Process only one simulation stem/slug", default="")
    args = ap.parse_args()

    init_db()
    db = SessionLocal()
    ffmpeg_exe = shutil.which("ffmpeg") or "ffmpeg"
    ffprobe_exe = shutil.which("ffprobe") or "ffprobe"
    backup_dir = ROOT_DIR / "backups" / "silent_videos_baseline"
    backup_dir.mkdir(parents=True, exist_ok=True)

    sims = db.query(Simulation).order_by(Simulation.chapter_number, Simulation.slug).all()
    results = []
    for sim in sims:
        stem = Path(sim.video_url).stem if sim.video_url else sim.slug
        if stem == "ch4_coc_khoan_nhoi":
            # Skip hero flagship (already Full HD 1080p PBR + Avatar PiP lecture)
            continue
        if args.only and args.only not in (stem, sim.slug):
            continue
        res = process_simulation(sim, db, ffmpeg_exe, ffprobe_exe, backup_dir)
        results.append(res)
        print(
            f"[{'OK' if res.get('ok') else 'WARN'}] {res['stem']} | stages={res.get('stages')} | dur={res.get('duration_sec')}s | offset={res.get('start_offset_ms')}ms | delta={res.get('duration_delta_ms')}ms | size={res.get('size_bytes')}B",
            flush=True,
        )

    ok_cnt = sum(1 for r in results if r.get("has_audio"))
    print(f"BATCH_VOICE_DONE total={len(results)} with_audio={ok_cnt}", flush=True)
    return 0 if ok_cnt == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
