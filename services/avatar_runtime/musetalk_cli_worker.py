"""Isolated MuseTalk 1.5 CUDA Batch Runner (runs inside external Py3.10 .musetalk_venv)."""
from __future__ import annotations

import argparse
import copy
import json
import os
import subprocess
import sys
import time
from pathlib import Path


def main() -> int:
    parser = argparse.ArgumentParser(description="TLU SmartBook MuseTalk 1.5 Batch Lipsync Worker")
    parser.add_argument("--muse-root", required=True)
    parser.add_argument("--avatar-id", default="tlu_avatar_v94_stream")
    parser.add_argument("--video-path", required=True)
    parser.add_argument("--job-json", required=True)
    parser.add_argument("--out-report", required=True)
    parser.add_argument("--ffmpeg-exe", default="ffmpeg")
    parser.add_argument("--batch-size", type=int, default=4)
    parser.add_argument("--fps", type=int, default=25)
    parser.add_argument("--gpu-id", type=int, default=0)
    args0 = parser.parse_args()

    muse_root = Path(args0.muse_root).resolve()
    sys.path.insert(0, str(muse_root))
    os.chdir(str(muse_root))
    os.environ["PYTHONUTF8"] = "1"
    os.environ["PYTHONIOENCODING"] = "utf-8"

    jobs = json.loads(Path(args0.job_json).read_text(encoding="utf-8")).get("jobs", [])
    t_load0 = time.perf_counter()

    import argparse as _arg
    import cv2
    import numpy as np
    import torch
    import scripts.realtime_inference as rt

    rt.args = _arg.Namespace(
        version="v15",
        ffmpeg_path="",
        gpu_id=args0.gpu_id,
        vae_type="sd-vae",
        unet_config="models/musetalkV15/musetalk.json",
        unet_model_path="models/musetalkV15/unet.pth",
        whisper_dir="models/whisper",
        inference_config="",
        bbox_shift=0,
        result_dir="./results/realtime",
        extra_margin=10,
        fps=args0.fps,
        audio_padding_length_left=2,
        audio_padding_length_right=2,
        batch_size=args0.batch_size,
        output_vid_name=None,
        use_saved_coord=False,
        saved_coord=False,
        parsing_mode="jaw",
        left_cheek_width=90,
        right_cheek_width=90,
        skip_save_images=False,
    )

    rt.device = torch.device(f"cuda:{args0.gpu_id}" if torch.cuda.is_available() else "cpu")
    rt.vae, rt.unet, rt.pe = rt.load_all_model(
        unet_model_path=rt.args.unet_model_path,
        vae_type=rt.args.vae_type,
        unet_config=rt.args.unet_config,
        device=rt.device,
    )
    rt.timesteps = torch.tensor([0], device=rt.device)
    rt.pe = rt.pe.half().to(rt.device)
    rt.vae.vae = rt.vae.vae.half().to(rt.device)
    rt.unet.model = rt.unet.model.half().to(rt.device)
    rt.audio_processor = rt.AudioProcessor(feature_extractor_path=rt.args.whisper_dir)
    rt.weight_dtype = rt.unet.model.dtype
    rt.whisper = rt.WhisperModel.from_pretrained(rt.args.whisper_dir).to(device=rt.device, dtype=rt.weight_dtype).eval()
    rt.whisper.requires_grad_(False)
    rt.fp = rt.FaceParsing(left_cheek_width=90, right_cheek_width=90)

    avatar = rt.Avatar(
        avatar_id=args0.avatar_id,
        video_path=str(Path(args0.video_path).resolve()),
        bbox_shift=0,
        batch_size=args0.batch_size,
        preparation=False,
    )
    load_sec = round(time.perf_counter() - t_load0, 3)

    frame_cursor = 0
    results = []
    for item in jobs:
        audio_path = Path(item["audio_path"]).resolve()
        out_mp4 = Path(item["output_mp4"]).resolve()
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        t_ren0 = time.perf_counter()

        whisper_input_features, librosa_length = rt.audio_processor.get_audio_feature(
            str(audio_path), weight_dtype=rt.weight_dtype
        )
        whisper_chunks = rt.audio_processor.get_whisper_chunk(
            whisper_input_features,
            rt.device,
            rt.weight_dtype,
            rt.whisper,
            librosa_length,
            fps=args0.fps,
            audio_padding_length_left=rt.args.audio_padding_length_left,
            audio_padding_length_right=rt.args.audio_padding_length_right,
        )
        video_num = len(whisper_chunks)
        cycle_len = len(avatar.input_latent_list_cycle)
        start_idx = frame_cursor % cycle_len
        rotated_latents = avatar.input_latent_list_cycle[start_idx:] + avatar.input_latent_list_cycle[:start_idx]
        first_frame = avatar.frame_list_cycle[frame_cursor % len(avatar.frame_list_cycle)]
        h, w = first_frame.shape[:2]

        cmd = [
            args0.ffmpeg_exe,
            "-y",
            "-v", "error",
            "-f", "rawvideo",
            "-pix_fmt", "bgr24",
            "-s", f"{w}x{h}",
            "-r", str(args0.fps),
            "-i", "pipe:0",
            "-i", str(audio_path),
            "-map", "0:v:0",
            "-map", "1:a:0",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "19",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "128k",
            "-shortest",
            "-movflags", "+faststart",
            str(out_mp4),
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        gen = rt.datagen(whisper_chunks, rotated_latents, batch_size=args0.batch_size, device=str(rt.device))
        produced = 0
        try:
            with torch.no_grad():
                for whisper_batch, latent_batch in gen:
                    audio_feat = rt.pe(whisper_batch.to(rt.device))
                    latent_batch = latent_batch.to(device=rt.device, dtype=rt.unet.model.dtype)
                    pred = rt.unet.model(latent_batch, rt.timesteps, encoder_hidden_states=audio_feat).sample
                    pred = pred.to(device=rt.device, dtype=rt.vae.vae.dtype)
                    recon = rt.vae.decode_latents(pred)
                    for res_frame in recon:
                        if produced >= video_num:
                            break
                        idx = frame_cursor % len(avatar.frame_list_cycle)
                        x1, y1, x2, y2 = avatar.coord_list_cycle[idx]
                        combined = copy.deepcopy(avatar.frame_list_cycle[idx])
                        res_frame = cv2.resize(res_frame.astype(np.uint8), (x2 - x1, y2 - y1))
                        mask = avatar.mask_list_cycle[idx % len(avatar.mask_list_cycle)]
                        x_s, y_s, x_e, y_e = avatar.mask_coords_list_cycle[idx % len(avatar.mask_coords_list_cycle)]
                        roi_h, roi_w = y_e - y_s, x_e - x_s
                        if roi_h > 0 and roi_w > 0:
                            bg = combined[y_s:y_e, x_s:x_e].astype(np.float32)
                            fg = bg.copy()
                            fy1, fx1 = y1 - y_s, x1 - x_s
                            fy2, fx2 = y2 - y_s, x2 - x_s
                            if fy1 >= 0 and fx1 >= 0 and fy2 <= roi_h and fx2 <= roi_w:
                                fg[fy1:fy2, fx1:fx2] = res_frame.astype(np.float32)
                            alpha = mask[:, :, 0] if mask.ndim == 3 else mask
                            if alpha.shape[:2] != (roi_h, roi_w):
                                alpha = cv2.resize(alpha, (roi_w, roi_h))
                            a = (alpha.astype(np.float32) / 255.0)[:, :, None]
                            combined[y_s:y_e, x_s:x_e] = np.clip(fg * a + bg * (1.0 - a), 0, 255).astype(np.uint8)
                        proc.stdin.write(np.ascontiguousarray(combined, dtype=np.uint8).tobytes())
                        frame_cursor += 1
                        produced += 1
                    if produced >= video_num:
                        break
        finally:
            if proc.stdin:
                proc.stdin.close()
        err = proc.stderr.read().decode("utf-8", errors="replace") if proc.stderr else ""
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg encode failed ({rc}): {err[-500:]}")

        render_sec = round(time.perf_counter() - t_ren0, 3)
        vram_peak = round(torch.cuda.max_memory_allocated(rt.device) / (1024 * 1024), 1) if torch.cuda.is_available() else 0.0
        results.append({
            "output_mp4": str(out_mp4),
            "frames": produced,
            "render_seconds": render_sec,
            "fps_effective": round(produced / max(0.01, render_sec), 2),
            "vram_peak_mb": vram_peak,
        })

    Path(args0.out_report).write_text(
        json.dumps({"ok": True, "model_load_seconds": load_sec, "results": results}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
