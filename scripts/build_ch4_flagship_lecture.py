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
        1, 40,
        "Bước 1: Trắc đạc định vị tim cọc và hạ ống vách thép dẫn hướng.",
        "Giai đoạn 1: Định vị tim cọc sai số ±5cm và hạ ống vách dẫn hướng cao 15cm.",
        "Chào mừng các bạn đến với bài giảng kỹ thuật Chương bốn Mục bốn chấm hai về công nghệ thi công cọc khoan nhồi bê tông cốt thép theo giáo trình Trường Đại học Thủy lợi. Giai đoạn một: công tác chuẩn bị mặt bằng, khảo sát địa tầng bốn lớp và trắc đạc định vị tim cọc bằng máy toàn đạc điện tử với sai số cho phép nhỏ hơn năm xăng ti mét. Sau đó, dùng búa rung hạ ống vách thép dẫn hướng dày mười đến mười hai mi li mét, dài ba mét hai xuống nền đất và để nhô cao hơn mặt đất tự nhiên ít nhất mười lăm xăng ti mét nhằm bảo vệ miệng hố khoan và dẫn hướng cần khoan chính xác.",
    ),
    (
        41, 80,
        "Bước 2: Khoan tạo lỗ bằng cần Kelly và duy trì dung dịch Bentonite.",
        "Giai đoạn 2: Khoan tạo lỗ tới tầng chịu lực, giữ thành bằng dung dịch Bentonite.",
        "Giai đoạn hai: lắp đặt máy khoan xoay đúng tâm ống vách, hạ cần Kelly gắn gầu xoắn qua tầng đất đắp, tầng bùn sét yếu, lớp cát bão hòa cho đến khi mũi khoan chạm tầng đá hoặc cát cuội chịu lực ở độ sâu thiết kế âm mười hai mét. Trong suốt quá trình đào, bơm tuần hoàn dung dịch sét Bentonite từ trạm trộn để duy trì cột áp thủy tĩnh cao hơn mực nước ngầm tối thiểu một mét rưỡi đến hai mét, kiểm soát chặt tỷ trọng một phẩy không bốn đến một phẩy một năm gam trên xăng ti mét khối và độ nhớt phễu chuẩn nhằm chống sập vách hố khoan.",
    ),
    (
        81, 120,
        "Bước 3: Kiểm tra độ sâu và thổi rửa tuần hoàn đáy hố khoan.",
        "Giai đoạn 3: Thổi rửa tuần hoàn qua máy tách cát, khống chế cặn đáy < 5cm.",
        "Giai đoạn ba: ngay khi đạt cao trình thiết kế, rút cần khoan lùi máy khỏi vị trí hố và đo kiểm tra lại chiều sâu thực tế, đường kính cũng như độ thẳng đứng trục cọc không vượt quá một phần trăm. Sau đó tiến hành thổi rửa tuần hoàn hoặc thổi rửa ngược bằng khí nén qua hệ thống sàng tách cát tại trạm Bentonite để loại bỏ hoàn toàn mùn lắng đáy hố, bảo đảm hàm lượng cát dưới hai phần trăm và chiều dày cặn lắng không vượt quá năm xăng ti mét trước khi hạ cốt thép.",
    ),
    (
        121, 160,
        "Bước 4: Chế tạo, nghiệm thu và cẩu lắp hạ lồng cốt thép D1000.",
        "Giai đoạn 4: Hạ lồng thép có con kê bảo vệ 5–7cm và ba ống siêu âm CSL.",
        "Giai đoạn bốn: lắp dựng lồng cốt thép chủ đường kính thiết kế trên mặt bằng gia công sạch, hàn đai tăng cứng chống méo lồng và lắp đặt đầy đủ các bánh con kê bê tông bảo vệ dọc theo chu vi lồng với chiều dày lớp bảo vệ từ năm đến bảy xăng ti mét. Đồng thời buộc cố định ba ống thép siêu âm đường kính sáu mươi mi li mét được bịt kín hai đầu và đổ đầy nước sạch bên trong. Cần trục bánh xích cẩu lắp thẳng đứng hai điểm, nối lồng thép bằng hàn hoặc cóc nối đảm bảo tâm lồng trùng tim hố khoan và treo neo tạm trên miệng ống vách.",
    ),
    (
        161, 200,
        "Bước 5: Lắp đặt ống đổ Tremie kín nước và đặt nút cao su cách ly.",
        "Giai đoạn 5: Lắp ống Tremie ren kín nước cách đáy 20–30 cm và đặt nút cách ly.",
        "Giai đoạn năm: lắp nối từng đoạn ống đổ bê tông Tremie đường kính từ hai trăm đến hai trăm năm mươi mi li mét có gioăng cao su ren vặn kín nước, tránh rò rỉ dung dịch khoan lọt vào thân ống. Miệng dưới cùng của ống Tremie được điều chỉnh treo cách đáy hố khoan chính xác hai mươi đến ba mươi xăng ti mét. Tại phễu rót phía trên đặt quả bóng hoặc nút cao su cách ly nhằm ngăn khối bê tông mẻ đầu tiên tiếp xúc trực tiếp với dung dịch Bentonite trong lòng ống.",
    ),
    (
        201, 240,
        "Bước 6: Đổ mẻ bê tông đầu tiên từ xe trộn qua phễu Tremie.",
        "Giai đoạn 6: Đổ bê tông độ sụt 18–22cm đẩy nút cách ly xuống điền đầy đáy cọc.",
        "Giai đoạn sáu: kiểm tra kỹ độ sụt hỗn hợp bê tông từ xe trộn tại công trường đạt mười tám đến hai mươi hai xăng ti mét, cường độ thiết kế và thời gian ninh kết chậm. Mở van đổ nhanh mẻ bê tông đầu tiên với thể tích đủ lớn để thắng áp lực thủy tĩnh, đẩy nút cao su xuống đáy hố và nhấn chìm chân ống Tremie ngập trong bê tông tối thiểu một mét, dâng khối bê tông đặc chắc từ dưới đáy lên trên mà không bị phân tầng.",
    ),
    (
        241, 280,
        "Bước 7: Đổ liên tục và rút dần ống Tremie, giữ độ ngập tối thiểu 2m.",
        "Giai đoạn 7: Rút dần các đốt Tremie, luôn giữ đầu ống ngập sâu ≥ 2m trong bê tông.",
        "Giai đoạn bảy: quá trình đổ bê tông phải diễn ra liên tục không gián đoạn, đồng thời bơm thu hồi dung dịch Bentonite trào lên mặt đất về bể chứa tách cát. Kỹ thuật viên đo cao trình mặt bê tông liên tục bằng dây dọi trước khi tháo cắt từng đốt ống Tremie ở trên, nguyên tắc sống còn là chân ống Tremie phải luôn ngập sâu trong bê tông mới ít nhất hai mét, tuyệt đối không nhấc hẫng lên khỏi mặt bê tông gây thắt cổ cọc hoặc lẫn bùn vào thân cọc.",
    ),
    (
        281, 320,
        "Bước 8: Đổ bê tông vượt cao trình thiết kế và rút ống vách bảo vệ.",
        "Giai đoạn 8: Đổ cao hơn cao trình cắt đầu cọc 0,5–1m và rút ống vách thép.",
        "Giai đoạn tám: tiếp tục cấp bê tông cho đến khi cao trình đỉnh bê tông vượt cao hơn cốt thiết kế cắt đầu cọc từ nửa mét đến một mét nhằm loại bỏ hoàn toàn phần bê tông yếu lẫn vữa bùn nổi ở lớp trên cùng. Sau khi kết thúc đổ bê tông, dùng cẩu rung từ từ rút ống vách bảo vệ đầu cọc thẳng đứng tránh làm xô lệch bê tông tươi, đồng thời hoàn thiện rào che chắn miệng hố.",
    ),
    (
        321, 360,
        "Bước 9: Nghiệm thu chất lượng (CSL, PIT, nén tĩnh) & phòng ngừa sự cố.",
        "Giai đoạn 9: Đo siêu âm CSL, kiểm tra PIT, nén tĩnh và phòng ngừa sự cố Mục 4.2.8.",
        "Giai đoạn chín: sau bảy đến hai mươi tám ngày dưỡng hộ, tiến hành kiểm tra đồng bộ chất lượng cọc khoan nhồi: thả đầu dò phát thu siêu âm qua ba ống CSL kiểm tra tính liên tục toàn thân cọc, đo thí nghiệm biến dạng nhỏ PIT bằng búa gõ đầu cọc, khoan lấy lõi hoặc thử tải tĩnh và hộp tải trọng Osterberg đối chứng sức chịu tải. Ngoài ra, theo Mục bốn chấm hai chấm tám, kỹ sư cần chủ động kiểm soát bốn rủi ro công trường gồm sập thành hố khoan, kẹt lồng cốt thép, tắc nghẽn ống Tremie và đọng bùn đáy để bảo đảm an toàn bền vững công trình.",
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
    if not (frames_dir / "frame_0360.png").is_file():
        raise FileNotFoundError(f"Missing 360 rendered HD frames at {frames_dir}")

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
        mt_report = run_musetalk_batch([{"audio_path": str(full_audio_wav), "output_mp4": str(avatar_raw_mp4)}], batch_size=2, timeout=900)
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
