"""Assemble Multi-Chapter Full HD 1920x1080 Narrated Blender Teaching Videos + Update Catalog/DB."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR))

from services.api.app.database import SessionLocal, init_db
from services.api.app.models import Simulation, SimulationManifest
from services.avatar_runtime.lipsync_provider import measure_av_sync, write_vtt_file
from services.avatar_runtime.tts_adapter import synthesize_avatar_speech

SCENE_SCRIPTS: dict[str, dict] = {
    "ch1_cau_tao_ba_pha_mong": {
        "slug": "ch1-three-phase-soil-foundations",
        "stages": [
            (1, 24, "Mục 1.1: Mô hình cấu tạo 3 pha của đất (Pha rắn - Pha lỏng - Pha khí).",
             "Chương một Mục một chấm một: Cấu tạo ba pha của đất tự nhiên gồm pha rắn là khung hạt khoáng vật chịu lực chính, pha lỏng là nước tự do và nước liên kết trong lỗ rỗng, cùng pha khí chiếm phần thể tích còn lại."),
            (25, 48, "Mục 1.2: Ảnh hưởng của hệ số rỗng e và độ ẩm w tới độ lún & tính thấm.",
             "Sự thay đổi tỷ lệ thể tích lỗ rỗng và nước quyết định tính nén lún của nền đất yếu cũng như khả năng thấm qua cát sỏi bão hòa dưới mực nước ngầm công trình."),
            (49, 72, "Mục 1.3.2: Truyền tải trọng của Móng nông (Đơn, Băng, Bè có sườn).",
             "Với tải trọng vừa và tầng đất mặt đủ tốt, móng đơn, móng băng và móng bè bê tông cốt thép phân bố ứng suất tiếp xúc trực tiếp xuống các lớp đất phía trên ở độ sâu nông."),
            (73, 96, "Mục 1.3.3: Móng cọc truyền tải trọng qua bùn yếu xuống tầng chịu lực sâu.",
             "Khi lớp mặt là bùn sét yếu dày, móng cọc truyền tải trọng qua ma sát thành và sức kháng mũi xuyên qua tầng đất yếu ngàm chắc vào tầng cát chặt hoặc đá chịu lực bên dưới."),
        ],
    },
    "ch2_bac_tham_gia_tai": {
        "slug": "ch2-pvd-preloading-vacuum",
        "stages": [
            (1, 24, "Mục 2.3.1: Cấu tạo Bấc thấm PVD và máy cắm bấc cần Mandrel.",
             "Chương hai Mục hai chấm ba: Bấc thấm đứng PVD cấu tạo từ lõi nhựa dẫn nước xẻ rãnh bọc vải lọc không dệt, được máy chuyên dụng lắp cần Mandrel cắm xuống hết chiều dày tầng bùn sét yếu."),
            (25, 48, "Nguyên lý rút ngắn đường thoát nước xuyên tâm theo lưới tam giác / vuông.",
             "Nhờ hệ bấc thấm bố trí cách nhau một đến một mét rưỡi, nước lỗ rỗng không phải thoát thẳng đứng hàng chục mét mà chỉ cần chảy ngang vào bản bấc gần nhất rồi thoát lên trên."),
            (49, 72, "Đệm cát thoát nước ngang, vải địa kỹ thuật và ống thu nước.",
             "Phía trên đầu các dải bấc thấm bố trí vải địa kỹ thuật ngăn bùn, lớp đệm cát thô dày bốn mươi đến năm mươi xăng ti mét cùng các ống thu nước ngang dẫn nước thoát ra rãnh biên."),
            (73, 96, "Mục 2.3.2: Đắp gia tải từng đợt & quan trắc mốc đo lún cố kết.",
             "Tiến hành đắp đất gia tải thành từng cấp kết hợp quan trắc mốc đo lún và áp lực nước lỗ rỗng đến khi đạt độ cố kết yêu cầu mới dỡ tải hoặc thi công kết cấu công trình."),
        ],
    },
    "ch2_the_nen_lop_dem": {
        "slug": "ch2-soil-replacement-cushion",
        "stages": [
            (1, 24, "Mục 2.2: Phạm vi áp dụng & đào bỏ tầng đất yếu dưới đáy móng.",
             "Chương hai Mục hai chấm hai: Giải pháp thế nền được áp dụng khi lớp đất yếu nằm sát mặt đất dày từ một đến ba mét, tiến hành đào bỏ hoàn toàn lớp bùn yếu trong phạm vi đáy móng mở rộng."),
            (25, 48, "Trải vải địa kỹ thuật ngăn lẫn bùn tại đáy hố đào.",
             "Sau khi bơm thoát nước giữ khô đáy hố, trải lớp vải địa kỹ thuật cường độ cao dọc đáy và vát mái ta luy để ngăn bùn mềm trộn lẫn lên vật liệu đệm mới."),
            (49, 72, "Rải & đầm chặt từng lớp đệm cát hạt trung/thô hoặc đá dăm.",
             "Vật liệu cát thô sạch hoặc cấp phối đá dăm được rải từng lớp dày hai mươi lăm đến ba mươi xăng ti mét, tưới ẩm bão hòa và lu rung đạt độ chặt K chín lăm đến chín tám trở lên."),
            (73, 96, "Phân bố lại ứng suất dưới đáy móng nông & kiểm tra nghiệm thu.",
             "Lớp đệm cát đầm chặt giúp phân tán ứng suất đáy móng theo góc truyền ba mươi đến bốn mươi lăm độ xuống nền đất bên dưới và được kiểm tra bằng thí nghiệm tấm nén tĩnh."),
        ],
    },
    "ch3_khoan_phut_man_chong_tham": {
        "slug": "ch3-grout-curtain-sleeve-pipe",
        "stages": [
            (1, 24, "Mục 3.1–3.2: Nguy cơ dòng thấm & áp lực đẩy ngược dưới công trình thủy lợi.",
             "Chương ba Mục ba chấm hai: Dưới đáy đập thủy lợi đặt trên nền cát sỏi hoặc đá nứt nẻ, dòng thấm tạo áp lực đẩy ngược lớn và nguy cơ xói ngầm mang trôi hạt đất nền."),
            (25, 48, "Khoan phụt màn chống thấm đa hàng từ trạm trộn vữa xi măng–bentonite.",
             "Trạm trộn cung cấp vữa xi măng hoặc vữa xi măng sét theo áp lực kiểm soát bơm xuống nhiều hàng lỗ khoan sâu dưới chân đập nhằm lấp kín khe nứt và lỗ rỗng liên thông."),
            (49, 72, "Mục 3.3.3: Cấu tạo Ống Măng séc, Vữa áo & Bộ Tampon kép trong cát sỏi.",
             "Trên nền cát sỏi rời rạc dễ sập thành, lỗ khoan được bọc vữa áo rồi đặt ống măng séc đục lỗ bọc màng cao su một chiều cùng bộ tampon kép cô lập phụt từng phân đoạn."),
            (73, 96, "Nghiệm thu kiểm tra chất lượng màn chống thấm (Ép nước Lugeon).",
             "Hiệu quả màn chống thấm được kiểm chứng bằng lỗ khoan kiểm tra ép nước Lugeon và giếng đo áp lực thấm hạ lưu nhằm xác nhận gradien thấm đã hạ xuống mức an toàn."),
        ],
    },
    "ch5_ho_mong_he_chong_do": {
        "slug": "ch5-deep-excavation-urban",
        "stages": [
            (1, 24, "Mục 5.1–5.2: Bài toán bảo vệ hố móng sâu đô thị & công trình lân cận.",
             "Chương năm Giải pháp bảo vệ hố móng: Trong đô thị có nhà dân kề sát và mực nước ngầm cao, hố đào sâu đòi hỏi tường chắn kín nước đủ cứng nhằm khống chế chuyển vị và lún vùng lân cận."),
            (25, 48, "Thi công tường cừ thép Larsen / Tường vây trước khi đào đất.",
             "Trước khi đào hố móng, hạ các thanh cừ thép Larsen liên kết ngàm khóa hoặc tường trong đất cắm sâu qua đáy hố đào vào tầng đất ít thấm nhằm ngăn sụt lở và chống thấm từ ngoài vào."),
            (49, 72, "Đào hố móng phân tầng kết hợp lắp hệ giằng chống & 2 tầng neo đất dự ứng lực.",
             "Máy đào hạ cao trình theo từng đợt đào sâu kết hợp lắp thanh chống thép chữ H hoặc khoan phụt kéo căng hai tầng neo trong đất dự ứng lực truyền lực vào vùng đất ổn định."),
            (73, 96, "Quan trắc mực nước ngầm, chuyển vị tường vây & hoàn thiện đáy móng.",
             "Trong suốt quá trình bơm hạ mực nước ngầm và thi công đài móng, hệ quan trắc Inclinometer và mốc lún lân cận giúp kỹ sư kịp thời phát hiện chuyển vị bất thường."),
        ],
    },
    "ch6_bim_4d_digital_twin": {
        "slug": "ch6-bim4d-iot-digital-twin",
        "stages": [
            (1, 24, "Mục 6.2.1–6.2.2: Mô hình BIM 3D nền móng tích hợp tiến độ 4D.",
             "Chương sáu Mục sáu chấm hai: Mô hình BIM 3D và 4D gắn trực tiếp tiến độ thi công lên các cấu kiện cọc, đài móng, tường vây giúp lập kế hoạch nguồn lực và theo dõi trạng thái từng ngày."),
            (25, 48, "Mục 6.2.3: Kiểm tra xung đột (Clash Detection) giữa cọc, đài & hạ tầng ngầm.",
             "Công cụ kiểm tra xung đột tự động phát hiện giao cắt hình học giữa cọc khoan nhồi, cọc xiên, thanh neo dự ứng lực và đường ống kỹ thuật ngầm trước khi thi công ngoài công trường."),
            (49, 72, "Mục 6.4: Kết nối cảm biến IoT quan trắc lún, nghiêng và áp lực nước ngầm.",
             "Các cảm biến công trường gồm ống đo nghiêng Inclinometer, đầu đo áp lực nước lỗ rỗng Piezometer và mốc đo lún truyền dữ liệu liên tục về bảng điều hành trung tâm."),
            (73, 96, "Mục 6.5–6.6: Liên kết DMS – BIM – IoT – GIS hướng tới Digital Twin.",
             "Việc tích hợp hệ thống quản lý hồ sơ DMS, mô hình BIM, quan trắc IoT và bản đồ GIS tạo nên Bản sao số Digital Twin phục vụ quản lý chất lượng và an toàn công trình nền móng."),
        ],
    },
}


def assemble_scene_hd_video(scene_id: str, cfg: dict, ffmpeg_exe: str) -> dict:
    frames_dir = ROOT_DIR / "storage" / "models" / scene_id / "frames_hd"
    if not (frames_dir / "frame_0096.png").is_file():
        raise FileNotFoundError(f"Missing 96 HD frames for {scene_id} at {frames_dir}")

    with tempfile.TemporaryDirectory() as tmpd:
        tmp = Path(tmpd)
        seg_mp4s: list[Path] = []
        wavs: list[tuple[Path, float]] = []
        vtt_chunks = []
        cur_t = 0.0

        for idx, (f_start, f_end, sub_vi, nar_vi) in enumerate(cfg["stages"], start=1):
            tts = synthesize_avatar_speech(nar_vi, rate=1.0)
            speech_dur = float(tts["duration_sec"])
            pad_sec = round(max(0.35, 1.5 - speech_dur), 4)
            dur = round(speech_dur + pad_sec, 4)
            wavs.append((Path(tts["wav_path"]), pad_sec))

            seg_frames_dir = tmp / f"seg_{idx}"
            seg_frames_dir.mkdir(parents=True, exist_ok=True)
            for k, sf in enumerate(range(f_start, f_end + 1), start=1):
                shutil.copy2(frames_dir / f"frame_{sf:04d}.png", seg_frames_dir / f"s_{k:04d}.png")

            n_f = f_end - f_start + 1
            src_fps = max(0.5, n_f / dur)
            seg_mp4 = tmp / f"seg_{idx}.mp4"
            subprocess.run(
                [
                    ffmpeg_exe, "-y", "-v", "error",
                    "-framerate", f"{src_fps:.4f}",
                    "-i", str(seg_frames_dir / "s_%04d.png"),
                    "-r", "24", "-t", f"{dur:.4f}",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    str(seg_mp4),
                ],
                check=True,
            )
            seg_mp4s.append(seg_mp4)
            vtt_chunks.append({"index": idx - 1, "text": sub_vi, "start_sec": cur_t, "end_sec": cur_t + dur})
            cur_t += dur

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_mp4s), encoding="utf-8")
        silent_mp4 = tmp / "silent_1080p.mp4"
        subprocess.run(
            [ffmpeg_exe, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_mp4)],
            check=True,
        )

        full_wav = tmp / "full.wav"
        fc = "".join(f"[{i}:a]apad=pad_dur={pad:.4f}[a{i}];" for i, (_, pad) in enumerate(wavs))
        fc += "".join(f"[a{i}]" for i in range(len(wavs))) + f"concat=n={len(wavs)}:v=0:a=1[aout]"
        aud_cmd = [ffmpeg_exe, "-y", "-v", "error"]
        for w, _ in wavs:
            aud_cmd += ["-i", str(w)]
        aud_cmd += ["-filter_complex", fc, "-map", "[aout]", str(full_wav)]
        subprocess.run(aud_cmd, check=True)

        vtt_out = ROOT_DIR / "storage" / "videos" / f"{scene_id}.vtt"
        write_vtt_file(vtt_chunks, vtt_out)
        (ROOT_DIR / "storage" / "models" / scene_id / "captions.vtt").write_text(vtt_out.read_text(encoding="utf-8"), encoding="utf-8")

        srt_lines = []
        for idx_c, c in enumerate(vtt_chunks, start=1):
            def _srt_t(sec: float) -> str:
                ms = int(round((sec - int(sec)) * 1000))
                return f"{int(sec//3600):02d}:{int((sec%3600)//60):02d}:{int(sec%60):02d},{ms:03d}"
            srt_lines.extend([str(idx_c), f"{_srt_t(c['start_sec'])} --> {_srt_t(c['end_sec'])}", c["text"], ""])
        (ROOT_DIR / "storage" / "models" / scene_id / "captions.srt").write_text("\n".join(srt_lines), encoding="utf-8")

        hd_mp4 = ROOT_DIR / "storage" / "videos" / f"{scene_id}.mp4"
        subprocess.run(
            [
                ffmpeg_exe, "-y", "-v", "error",
                "-i", str(silent_mp4), "-i", str(full_wav),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                "-shortest", "-movflags", "+faststart",
                str(hd_mp4),
            ],
            check=True,
        )
        shutil.copy2(hd_mp4, ROOT_DIR / "storage" / "models" / scene_id / "animation.mp4")

        sync = measure_av_sync(hd_mp4)
        print(f"BUILT_HD_VIDEO:{scene_id} dur={sync.get('video_duration_sec')}s drift={sync.get('duration_delta_ms')}ms size={hd_mp4.stat().st_size//1024}KB", flush=True)
        return {"scene_id": scene_id, "slug": cfg["slug"], **sync}


def main() -> int:
    ffmpeg_exe = shutil.which("ffmpeg")
    if not ffmpeg_exe:
        raise RuntimeError("ffmpeg missing on PATH")
    init_db()

    results = []
    for scene_id, cfg in SCENE_SCRIPTS.items():
        results.append(assemble_scene_hd_video(scene_id, cfg, ffmpeg_exe))

    # Sync accurate metadata in DB SimulationManifest + VIDEO_CATALOG.json
    hd_scene_ids = {"ch4_coc_khoan_nhoi"} | set(SCENE_SCRIPTS.keys())
    with SessionLocal() as db:
        for sim in db.query(Simulation).all():
            sm = db.query(SimulationManifest).filter(SimulationManifest.simulation_id == sim.id).first()
            if not sm:
                continue
            vid_stem = Path(sim.video_url or "").stem
            if vid_stem in hd_scene_ids:
                sm.quality_tier = "high_quality"
                sm.review_status = "published" if vid_stem == "ch4_coc_khoan_nhoi" else "pending_review"
                sm.audit_notes = (
                    "Full HD 1920x1080 @ 24fps (360 frame Blender PBR + Thuyết minh + MuseTalk Avatar PiP V3.1)"
                    if vid_stem == "ch4_coc_khoan_nhoi"
                    else "Full HD 1920x1080 @ 24fps (96 frame Blender đa góc nhìn V3.1 + Thuyết minh Piper + Phụ đề) — Chờ chuyên gia nghiệm thu."
                )
            else:
                sm.quality_tier = "preview"
                sm.review_status = "pending_review"
                sm.audit_notes = "Quick Preview 960x540 (Có thuyết minh Piper + Phụ đề VTT) — Chưa kết xuất Full HD."
        db.commit()

    # Rebuild honest VIDEO_CATALOG.json via ffprobe across all MP4s in storage/videos
    ffprobe = shutil.which("ffprobe")
    catalog = []
    for mp4 in sorted((ROOT_DIR / "storage" / "videos").glob("*.mp4")):
        probe = json.loads(
            subprocess.check_output(
                [ffprobe, "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate,duration", "-of", "json", str(mp4)],
                text=True,
            )
        )
        v_st = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), {})
        a_st = next((s for s in probe.get("streams", []) if s.get("codec_type") == "audio"), None)
        w = int(v_st.get("width") or 0)
        h = int(v_st.get("height") or 0)
        dur = round(float(v_st.get("duration") or 0.0), 2)
        is_lec = mp4.stem.endswith("_lecture")
        base_stem = mp4.stem.removesuffix("_lecture")
        is_hd = w >= 1920 and h >= 1080
        catalog.append(
            {
                "filename": mp4.name,
                "scene_id": base_stem,
                "url": f"/storage/videos/{mp4.name}",
                "vtt_url": f"/storage/videos/{mp4.stem}.vtt" if mp4.with_suffix(".vtt").is_file() else (f"/storage/videos/{base_stem}.vtt" if (ROOT_DIR / "storage" / "videos" / f"{base_stem}.vtt").is_file() else None),
                "width": w,
                "height": h,
                "duration_sec": dur,
                "has_audio": a_st is not None,
                "has_avatar_pip": is_lec,
                "quality_tier": "full_hd_teaching" if is_hd else "quick_preview_540p",
                "rebuilt_v31": base_stem in hd_scene_ids,
                "expert_verified": base_stem == "ch4_coc_khoan_nhoi",
                "size_kb": round(mp4.stat().st_size / 1024, 1),
            }
        )
    (ROOT_DIR / "storage" / "videos" / "VIDEO_CATALOG.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"UPDATED_VIDEO_CATALOG total={len(catalog)} hd={sum(1 for c in catalog if c['width']>=1920)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
