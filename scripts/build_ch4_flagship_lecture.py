"""Orchestrate Flagship Ch.4 Full HD Narrated Video + TLU AI Tutor Composited Lecture MP4."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import time
import wave
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from services.api.app.database import SessionLocal, init_db
from services.avatar_runtime.avatar_renderer import composite_avatar_pip_video
from services.avatar_runtime.lipsync_provider import measure_av_sync, run_musetalk_batch, write_vtt_file
from services.avatar_runtime.tts_adapter import synthesize_avatar_speech

CH4_STAGES = [
    (
        1, 20,
        "Bước 1: Định vị tim cọc và hạ ống vách thép dẫn hướng.",
        "Giai đoạn một: Định vị tim cọc và hạ ống vách thép dẫn hướng.",
        "Giai đoạn một: Định vị tim cọc theo lưới trục thiết kế và hạ ống vách thép dẫn hướng dài ba mét hai, cao hơn mặt đất tự nhiên mười lăm xăng ti mét để giữ ổn định miệng hố khoan.",
    ),
    (
        21, 40,
        "Bước 2: Khoan tạo lỗ và bơm dung dịch Bentonite giữ thành.",
        "Giai đoạn hai: Khoan xoay cần Kelly tới tầng đất chịu lực và bơm Bentonite.",
        "Giai đoạn hai: Máy khoan xoay đưa cần Kelly và gầu xoắn khoan qua các lớp đất yếu đến tầng sỏi chịu lực ở độ sâu âm mười hai mét, kết hợp bơm dung dịch Bentonite tạo áp lực thủy tĩnh giữ thành hố.",
    ),
    (
        41, 60,
        "Bước 3: Thổi rửa tuần hoàn và vệ sinh đáy hố khoan.",
        "Giai đoạn ba: Rút cần khoan và thổi rửa cặn lắng đáy hố.",
        "Giai đoạn ba: Máy khoan rút gầu lên và di chuyển lùi khỏi miệng hố. Thực hiện thổi rửa tuần hoàn dung dịch Bentonite qua máy tách cát để loại bỏ bùn lắng đáy hố khoan.",
    ),
    (
        61, 80,
        "Bước 4: Cẩu lắp và hạ lồng cốt thép có con kê định tâm.",
        "Giai đoạn bốn: Hạ lồng cốt thép D1000 kèm con kê và ba ống siêu âm.",
        "Giai đoạn bốn: Cần trục bánh xích cẩu lắp và hạ lồng cốt thép xuống đúng cao trình, bố trí đầy đủ các bánh con kê bê tông bảo vệ lớp bê tông, cùng ba ống siêu âm kiểm tra chất lượng.",
    ),
    (
        81, 100,
        "Bước 5: Lắp ống đổ bê tông Tremie và đặt nút cách ly.",
        "Giai đoạn năm: Lắp ống Tremie kín nước cách đáy hố 20–30 cm.",
        "Giai đoạn năm: Lắp đặt các đốt ống Tremie ren kín nước cách đáy hố từ hai mươi đến ba mươi xăng ti mét và đặt nút cao su cách ly tại phễu đổ trước mẻ bê tông đầu tiên.",
    ),
    (
        101, 120,
        "Bước 6: Đổ bê tông liên tục từ đáy lên đẩy dung dịch khoan.",
        "Giai đoạn sáu: Xe trộn cấp bê tông chảy liên tục đẩy dung dịch trào lên.",
        "Giai đoạn sáu: Xe trộn cấp bê tông độ sụt cao chảy qua phễu, đẩy nút cách ly xuống đáy hố và điền đầy thân cọc từ dưới lên trên để tránh phân tầng bê tông.",
    ),
    (
        121, 140,
        "Bước 7: Rút dần đốt ống Tremie, giữ độ ngập tối thiểu 2 mét.",
        "Giai đoạn bảy: Rút dần ống Tremie, luôn giữ đầu ống ngập sâu ≥ 2m.",
        "Giai đoạn bảy: Vừa đổ bê tông dâng cao vừa rút cắt dần các đốt ống trên, luôn đảm bảo chân ống Tremie ngập sâu trong bê tông tối thiểu hai mét để không gây thắt cổ cọc.",
    ),
    (
        141, 160,
        "Bước 8: Hoàn thiện đầu cọc và rút ống vách bảo vệ.",
        "Giai đoạn tám: Hoàn thiện thân cọc bê tông cốt thép và rút ống vách.",
        "Giai đoạn tám: Đổ bê tông vượt cao trình cắt đầu cọc theo thiết kế, sau đó rút lên ống vách thép đầu cọc và thu dọn dung dịch bentonite dư thừa.",
    ),
    (
        161, 180,
        "Bước 9: Kiểm tra chất lượng cọc bằng siêu âm và thí nghiệm PIT.",
        "Giai đoạn chín: Nghiệm thu chất lượng thân cọc (Siêu âm CSL & PIT).",
        "Giai đoạn chín: Sau khi bê tông đạt cường độ, tiến hành đo siêu âm xuyên cọc qua ba ống đặt sẵn và thí nghiệm biến dạng nhỏ PIT để xác nhận tính toàn vẹn của thân cọc BTCT.",
    ),
]


def _concat_wavs(wav_paths: list[Path], out_wav: Path) -> None:
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as out_w:
        for i, wp in enumerate(wav_paths):
            with wave.open(str(wp), "rb") as in_w:
                if i == 0:
                    out_w.setparams(in_w.getparams())
                out_w.writeframes(in_w.readframes(in_w.getnframes()))


def main() -> int:
    frames_dir = ROOT_DIR / "storage" / "models" / "ch4_coc_khoan_nhoi" / "frames_hd"
    if not (frames_dir / "frame_0180.png").is_file():
        raise FileNotFoundError(f"Missing 180 rendered HD frames at {frames_dir}")

    ffmpeg_exe = shutil.which("ffmpeg") or "ffmpeg"
    init_db()
    db = SessionLocal()

    with tempfile.TemporaryDirectory() as tmpd:
        tmp = Path(tmpd)
        wavs: list[Path] = []
        seg_mp4s: list[Path] = []
        vtt_chunks = []
        cur_t = 0.0

        for idx, (f_start, f_end, title, sub_vi, nar_vi) in enumerate(CH4_STAGES, start=1):
            tts = synthesize_avatar_speech(nar_vi, rate=1.0)
            speech_dur = float(tts["duration_sec"])
            pad_sec = round(max(0.35, 2.5 - speech_dur), 4)
            dur = round(speech_dur + pad_sec, 4)
            wav_p = Path(tts["wav_path"])
            wavs.append((wav_p, pad_sec))

            # Extract the exact 20 frames for this stage & stretch cleanly to segment duration at 24fps
            seg_frames_dir = tmp / f"seg_{idx}"
            seg_frames_dir.mkdir(parents=True, exist_ok=True)
            for k, src_f in enumerate(range(f_start, f_end + 1), start=1):
                shutil.copy2(frames_dir / f"frame_{src_f:04d}.png", seg_frames_dir / f"s_{k:04d}.png")

            n_frames = f_end - f_start + 1
            src_fps = max(1.0, n_frames / dur)
            seg_mp4 = tmp / f"seg_{idx}.mp4"
            subprocess.run(
                [
                    ffmpeg_exe, "-y", "-v", "error",
                    "-framerate", f"{src_fps:.4f}",
                    "-i", str(seg_frames_dir / "s_%04d.png"),
                    "-r", "24",
                    "-t", f"{dur:.4f}",
                    "-c:v", "libx264",
                    "-preset", "medium",
                    "-crf", "19",
                    "-pix_fmt", "yuv420p",
                    str(seg_mp4),
                ],
                check=True,
            )
            seg_mp4s.append(seg_mp4)
            vtt_chunks.append({"index": idx - 1, "text": sub_vi, "start_sec": cur_t, "end_sec": cur_t + dur})
            cur_t += dur

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_mp4s), encoding="utf-8")
        full_silent_mp4 = tmp / "blender_1080p_silent.mp4"
        subprocess.run(
            [ffmpeg_exe, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(full_silent_mp4)],
            check=True,
        )

        # Concat audio segments with exact matching per-segment pads so A/V duration aligns within 1 frame
        full_audio_wav = tmp / "full_narration.wav"
        fc = "".join(f"[{i}:a]apad=pad_dur={pad:.4f}[a{i}];" for i, (_, pad) in enumerate(wavs))
        fc += "".join(f"[a{i}]" for i in range(len(wavs))) + f"concat=n={len(wavs)}:v=0:a=1[aout]"
        aud_cmd = [ffmpeg_exe, "-y", "-v", "error"]
        for w, _ in wavs:
            aud_cmd += ["-i", str(w)]
        aud_cmd += ["-filter_complex", fc, "-map", "[aout]", str(full_audio_wav)]
        subprocess.run(aud_cmd, check=True)

        # Write unified .vtt & .srt
        vtt_out = ROOT_DIR / "storage" / "videos" / "ch4_coc_khoan_nhoi.vtt"
        write_vtt_file(vtt_chunks, vtt_out)
        srt_lines = []
        for idx_c, c in enumerate(vtt_chunks, start=1):
            def _srt_t(sec: float) -> str:
                ms = int(round((sec - int(sec)) * 1000))
                return f"{int(sec//3600):02d}:{int((sec%3600)//60):02d}:{int(sec%60):02d},{ms:03d}"
            srt_lines.extend([str(idx_c), f"{_srt_t(c['start_sec'])} --> {_srt_t(c['end_sec'])}", c["text"], ""])
        (ROOT_DIR / "storage" / "models" / "ch4_coc_khoan_nhoi" / "captions.srt").write_text("\n".join(srt_lines), encoding="utf-8")
        (ROOT_DIR / "storage" / "models" / "ch4_coc_khoan_nhoi" / "captions.vtt").write_text(vtt_out.read_text(encoding="utf-8"), encoding="utf-8")

        # 1. Produce standalone Full HD 1920x1080 Narrated Blender Video
        hd_out = ROOT_DIR / "storage" / "videos" / "ch4_coc_khoan_nhoi.mp4"
        subprocess.run(
            [
                ffmpeg_exe, "-y", "-v", "error",
                "-i", str(full_silent_mp4),
                "-i", str(full_audio_wav),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                "-shortest", "-movflags", "+faststart",
                str(hd_out),
            ],
            check=True,
        )
        shutil.copy2(hd_out, ROOT_DIR / "storage" / "models" / "ch4_coc_khoan_nhoi" / "animation.mp4")

        # 2. Produce TLU AI Tutor MuseTalk 1.5 CUDA Composited PiP Lecture MP4
        avatar_raw_mp4 = tmp / "avatar_full_lecture.mp4"
        lecture_out = ROOT_DIR / "storage" / "videos" / "ch4_coc_khoan_nhoi_lecture.mp4"
        mt_report = run_musetalk_batch([{"audio_path": str(full_audio_wav), "output_mp4": str(avatar_raw_mp4)}], batch_size=2)
        composite_avatar_pip_video(
            background_mp4=full_silent_mp4,
            avatar_mp4=avatar_raw_mp4,
            output_mp4=lecture_out,
            subtitle_srt_or_vtt=vtt_out,
            pip_width=360,
        )

        # Print exact empirical diagnostics
        sync_hd = measure_av_sync(hd_out)
        sync_lec = measure_av_sync(lecture_out)
        print("CH4_HD_METRICS:", json.dumps(sync_hd, ensure_ascii=False))
        print("CH4_LECTURE_METRICS:", json.dumps(sync_lec, ensure_ascii=False))
        print("MUSETALK_REPORT:", json.dumps(mt_report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
