"""Unified Avatar TTS Adapter — Piper Offline (IPA phoneme alignments) + optional Edge-TTS."""
from __future__ import annotations

import asyncio
import hashlib
import io
import json
import os
import re
import threading
import shutil
import tempfile
import time
import wave
from pathlib import Path
from typing import Any

import numpy as np

from services.api.app.config import settings
from .pronunciation import normalize_for_speech

VOICE_VERSION = "piper-vi_VN-vais1000-medium-v1"
TIMELINE_VERSION = 4

_VOICE_LOCK = threading.Lock()
_PIPER_VOICE: Any = None
_PIPER_ERROR: str = ""

_PAUSE_TOKENS = {"^", "$", ".", ",", "!", "?", ";", ":"}
_LEAD_STRESS_TOKENS = {"ˈ", "ˌ"}
_TRAIL_MOD_TOKENS = {"ː", "-", "̪", "ʰ", "ʷ", "ʲ", "ˀ", "̰", "1", "2", "3", "4", "5", "6", "7"}

# IPA phoneme -> 7 Visemes (matching viseme_0_rest..viseme_6_oh)
_VISEME_MAP = {
    "^": 0, "$": 0, " ": 0, ".": 0, ",": 0, "!": 0, "?": 0, ";": 0, ":": 0,
    "ˈ": 0, "ˌ": 0, "ː": 0, "-": 0, "̪": 0,
    "1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0, "7": 0,
    "m": 1, "b": 1, "p": 1, "ɓ": 1,
    "f": 2, "v": 2, "s": 2, "z": 2, "ʂ": 2, "ʐ": 2, "θ": 2, "ð": 2,
    "t": 2, "d": 2, "ɗ": 2, "n": 2, "l": 2, "r": 2, "ʃ": 2, "ʒ": 2,
    "i": 3, "e": 3, "ɛ": 3, "ɪ": 3, "j": 3, "ɲ": 3, "c": 3, "ɕ": 3,
    "ə": 4, "ɤ": 4, "ɯ": 4, "ɨ": 4, "ɜ": 4, "y": 4, "k": 4, "g": 4, "ɡ": 4, "ŋ": 4, "x": 4, "ɣ": 4, "h": 4,
    "a": 5, "ă": 5, "ɐ": 5, "ɑ": 5, "æ": 5, "ʌ": 5,
    "o": 6, "ɔ": 6, "u": 6, "ʊ": 6, "w": 6, "ɒ": 6,
}


def get_piper_model_paths() -> tuple[Path, Path]:
    base = settings.storage_path / "voices" / "piper" / "vi_VN-vais1000-medium"
    return base / "vi_VN-vais1000-medium.onnx", base / "vi_VN-vais1000-medium.onnx.json"


def piper_model_available() -> bool:
    onnx, cfg = get_piper_model_paths()
    try:
        import piper_tts  # noqa: F401
        return onnx.is_file() and cfg.is_file()
    except Exception:
        return False


def _load_piper():
    global _PIPER_VOICE, _PIPER_ERROR
    with _VOICE_LOCK:
        if _PIPER_VOICE is not None:
            return _PIPER_VOICE
        onnx, cfg = get_piper_model_paths()
        if not onnx.is_file() or not cfg.is_file():
            _PIPER_ERROR = f"Thiếu mô hình Piper tại {onnx}"
            raise FileNotFoundError(_PIPER_ERROR)
        from piper_tts import PiperVoice
        _PIPER_VOICE = PiperVoice.load(
            str(onnx),
            config_path=str(cfg),
            use_cuda=False,
            include_alignments=True,
        )
        _PIPER_ERROR = ""
        return _PIPER_VOICE


def phoneme_to_viseme(phoneme: str) -> int:
    if not phoneme:
        return 0
    if phoneme in _VISEME_MAP:
        return _VISEME_MAP[phoneme]
    for ch in phoneme:
        if ch in _VISEME_MAP and _VISEME_MAP[ch] != 0:
            return _VISEME_MAP[ch]
    return 4


def _compute_rms_25fps(pcm_int16: np.ndarray, sample_rate: int) -> list[float]:
    if pcm_int16.size == 0 or sample_rate <= 0:
        return []
    step = max(1, int(round(sample_rate / 25.0)))
    arr = pcm_int16.astype(np.float32) / 32768.0
    return [
        round(min(1.0, float(np.sqrt(np.mean(arr[i:i + step] ** 2))) * 5.2), 4)
        for i in range(0, len(arr), step)
    ]


def _smooth_viseme_timeline(
    timeline: list[dict[str, Any]],
    min_seg_s: float = 0.072,
    min_pause_s: float = 0.055,
) -> list[dict[str, Any]]:
    if len(timeline) <= 1:
        return timeline
    segs = [dict(item) for item in timeline if float(item.get("d", 0.0)) > 0]
    vowel_visemes = {3, 4, 5, 6}
    while len(segs) > 1:
        best_idx = -1
        best_dur = 1e9
        for i, s in enumerate(segs):
            v = int(s["v"])
            d = float(s["d"])
            if v == 0:
                if i == 0 or i == len(segs) - 1 or d >= min_pause_s:
                    continue
            else:
                thresh = 0.046 if v == 1 else min_seg_s
                if d >= thresh:
                    continue
            if d < best_dur:
                best_dur = d
                best_idx = i
        if best_idx < 0:
            break
        cur = segs[best_idx]
        prev_s = segs[best_idx - 1] if best_idx > 0 else None
        next_s = segs[best_idx + 1] if best_idx + 1 < len(segs) else None
        if prev_s is None:
            choose_next = True
        elif next_s is None:
            choose_next = False
        elif int(cur["v"]) == 0:
            choose_next = float(next_s["d"]) >= float(prev_s["d"])
        else:
            prev_v, next_v = int(prev_s["v"]), int(next_s["v"])
            if (next_v in vowel_visemes) and (prev_v not in vowel_visemes):
                choose_next = True
            elif (prev_v in vowel_visemes) and (next_v not in vowel_visemes):
                choose_next = False
            else:
                choose_next = float(next_s["d"]) >= float(prev_s["d"])

        if choose_next and next_s is not None:
            end_next = float(next_s["t"]) + float(next_s["d"])
            next_s["t"] = round(float(cur["t"]), 4)
            next_s["d"] = round(max(0.001, end_next - float(cur["t"])), 4)
        elif prev_s is not None:
            end_cur = float(cur["t"]) + float(cur["d"])
            prev_s["d"] = round(max(0.001, end_cur - float(prev_s["t"])), 4)
        segs.pop(best_idx)

        merged: list[dict[str, Any]] = []
        for s in segs:
            if merged and int(merged[-1]["v"]) == int(s["v"]) and (float(s["t"]) - (float(merged[-1]["t"]) + float(merged[-1]["d"]))) < 0.008:
                end_s = float(s["t"]) + float(s["d"])
                merged[-1]["d"] = round(max(0.001, end_s - float(merged[-1]["t"])), 4)
            else:
                merged.append(s)
        segs = merged
    return segs


def _alignments_to_timeline(alignments: list[Any] | None, sample_rate: int, total_samples: int) -> list[dict[str, Any]]:
    if not alignments or sample_rate <= 0:
        return []
    raw_items: list[tuple[int, str, float, float]] = []
    cursor = 0
    for al in alignments:
        n = int(getattr(al, "num_samples", 0) or 0)
        if n <= 0:
            continue
        ph = str(getattr(al, "phoneme", "") or "")
        t_start = cursor / sample_rate
        dur = n / sample_rate
        cursor += n
        raw_items.append((len(raw_items), ph, t_start, dur))

    resolved_vis: list[int] = [0] * len(raw_items)
    last_real_v = 0
    for idx, (_pos, ph, _ts, dur) in enumerate(raw_items):
        if ph in _PAUSE_TOKENS:
            v = 0
            last_real_v = 0
        elif ph == " ":
            if dur >= 0.085:
                v = 0
                last_real_v = 0
            else:
                nxt_v = 0
                for j in range(idx + 1, min(len(raw_items), idx + 4)):
                    nph = raw_items[j][1]
                    if nph in _PAUSE_TOKENS or nph == " ":
                        break
                    cand = phoneme_to_viseme(nph)
                    if cand != 0:
                        nxt_v = cand
                        break
                v = nxt_v or last_real_v
        elif ph in _LEAD_STRESS_TOKENS:
            nxt_v = 0
            for j in range(idx + 1, min(len(raw_items), idx + 4)):
                nph = raw_items[j][1]
                if nph in _PAUSE_TOKENS or nph == " ":
                    break
                cand = phoneme_to_viseme(nph)
                if cand != 0:
                    nxt_v = cand
                    break
            v = nxt_v or last_real_v
        elif ph in _TRAIL_MOD_TOKENS:
            v = last_real_v
        else:
            v = phoneme_to_viseme(ph)
            if v != 0:
                last_real_v = v
        resolved_vis[idx] = int(v)

    timeline: list[dict[str, Any]] = []
    for idx, (_pos, ph, t_start, dur) in enumerate(raw_items):
        vis = resolved_vis[idx]
        if timeline and timeline[-1]["v"] == vis and (t_start - (timeline[-1]["t"] + timeline[-1]["d"])) < 0.008:
            timeline[-1]["d"] = round(timeline[-1]["d"] + dur, 4)
        else:
            timeline.append({"t": round(t_start, 4), "d": round(dur, 4), "v": int(vis), "p": ph[:8]})
    if cursor > 0 and total_samples > 0:
        scale = (total_samples / sample_rate) / (cursor / sample_rate)
        if abs(scale - 1.0) > 0.01:
            for item in timeline:
                item["t"] = round(item["t"] * scale, 4)
                item["d"] = round(item["d"] * scale, 4)
    return _smooth_viseme_timeline(timeline)


def _gate_timeline_with_rms(
    timeline: list[dict[str, Any]],
    rms_env: list[float],
    duration_s: float,
    silence_thresh: float = 0.032,
) -> list[dict[str, Any]]:
    """Force mouth rest (v=0) during acoustic silence gaps and trailing waveform decay."""
    if not timeline or not rms_env:
        return timeline
    gated: list[dict[str, Any]] = []
    n_rms = len(rms_env)
    for seg in timeline:
        t0 = float(seg["t"])
        dur = float(seg["d"])
        v = int(seg.get("v", 0))
        i0 = max(0, min(n_rms - 1, int(t0 * 25.0)))
        i1 = max(i0 + 1, min(n_rms, int((t0 + dur) * 25.0 - 1e-4) + 1))
        seg_rms = rms_env[i0:i1]
        if v == 0 or not seg_rms or max(seg_rms) < silence_thresh:
            gated.append({**seg, "v": 0})
            continue
        # Trim trailing acoustic tail of sustained segments so mouth closes right when sound stops
        if dur > 0.12:
            active_end_idx = i1 - 1
            while active_end_idx > i0 and rms_env[active_end_idx] < silence_thresh:
                active_end_idx -= 1
            active_end_t = min(t0 + dur, (active_end_idx + 1) / 25.0)
            if active_end_t - t0 >= 0.05 and (t0 + dur - active_end_t) >= 0.06:
                gated.append({**seg, "d": round(active_end_t - t0, 4)})
                gated.append({"t": round(active_end_t, 4), "d": round((t0 + dur) - active_end_t, 4), "v": 0, "p": "_sil"})
                continue
        gated.append(seg)
    if duration_s > 0 and gated:
        last_rms_sil = len(rms_env) - 1
        while last_rms_sil > 0 and rms_env[last_rms_sil] < silence_thresh:
            last_rms_sil -= 1
        speech_end = (last_rms_sil + 1) / 25.0
        for item in gated:
            if float(item["t"]) >= speech_end and item["v"] != 0:
                item["v"] = 0
    return _smooth_viseme_timeline(gated)


def _split_sentence_cues(spoken_text: str, total_dur: float) -> list[dict[str, Any]]:
    parts = [p.strip() for p in re.split(r"(?<=[\.\!\?\:\;…])\s+", spoken_text) if p.strip()]
    if not parts:
        parts = [spoken_text]
    total_chars = max(1, sum(len(p) for p in parts))
    cues: list[dict[str, Any]] = []
    cursor = 0.0
    for idx, p in enumerate(parts):
        share = max(0.3, total_dur * (len(p) / total_chars))
        end_t = min(total_dur, cursor + share) if idx < len(parts) - 1 else total_dur
        cues.append({"index": idx, "text": p, "start_sec": round(cursor, 3), "end_sec": round(end_t, 3)})
        cursor = end_t
    return cues


def synthesize_avatar_speech(
    original_text: str,
    *,
    voice_id: str = VOICE_VERSION,
    rate: float = 1.0,
    printed_page: int | None = None,
    prefer_edge: bool = False,
) -> dict[str, Any]:
    """Synthesize Vietnamese speech for TLU AI Tutor with disk cache & IPA viseme timeline."""
    orig_text, spoken_text = normalize_for_speech(original_text, printed_page=printed_page)
    cache_dir = settings.storage_path / "audio" / "_avatar_tts"
    cache_dir.mkdir(parents=True, exist_ok=True)
    eff_rate = round(max(0.70, min(1.30, float(rate or 1.0))), 2)
    key = hashlib.sha256(f"{voice_id}|{eff_rate}|{spoken_text}".encode("utf-8")).hexdigest()[:24]
    wav_path = cache_dir / f"{key}.wav"
    meta_path = cache_dir / f"{key}.json"

    if wav_path.is_file() and meta_path.is_file():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        if int(meta.get("tl_v", 0)) == TIMELINE_VERSION:
            return {
                **meta,
                "original_text": orig_text,
                "spoken_text": spoken_text,
                "wav_path": str(wav_path),
                "audio_url": f"/api/v1/avatar/tts/{key}.wav",
                "cached": True,
            }

    t0 = time.perf_counter()
    if not prefer_edge and piper_model_available():
        voice = _load_piper()
        from piper_tts.config import SynthesisConfig
        length_scale = min(1.55, 1.0 + (1.0 - eff_rate) * 2.5) if eff_rate < 1.0 else max(0.75, 1.0 / eff_rate)
        syn_cfg = SynthesisConfig(length_scale=length_scale, noise_scale=0.5, noise_w_scale=0.333)
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            alignments = voice.synthesize_wav(spoken_text, wf, syn_config=syn_cfg, include_alignments=True)
        raw_wav = buf.getvalue()
        with wave.open(io.BytesIO(raw_wav), "rb") as rf:
            sr = rf.getframerate()
            nframes = rf.getnframes()
            pcm = np.frombuffer(rf.readframes(nframes), dtype=np.int16)

        duration_s = round(nframes / max(1, sr), 3)
        raw_timeline = _alignments_to_timeline(alignments, sr, nframes)
        rms_env = _compute_rms_25fps(pcm, sr)
        timeline = _gate_timeline_with_rms(raw_timeline, rms_env, duration_s)
        cues = _split_sentence_cues(spoken_text, duration_s)
        synth_ms = round((time.perf_counter() - t0) * 1000, 1)

        meta = {
            "backend": "piper",
            "voice_id": VOICE_VERSION,
            "tl_v": TIMELINE_VERSION,
            "rate": eff_rate,
            "sample_rate": sr,
            "duration_sec": duration_s,
            "original_text": orig_text,
            "spoken_text": spoken_text,
            "viseme_timeline": timeline,
            "rms_envelope": rms_env,
            "chunks": cues,
            "sync": "phoneme_viseme" if timeline else "audio_energy",
            "synth_ms": synth_ms,
        }
        tmp_w = wav_path.with_suffix(".wav.tmp")
        tmp_m = meta_path.with_suffix(".json.tmp")
        tmp_w.write_bytes(raw_wav)
        tmp_m.write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        os.replace(tmp_w, wav_path)
        os.replace(tmp_m, meta_path)
        return {
            **meta,
            "wav_path": str(wav_path),
            "audio_url": f"/api/v1/avatar/tts/{key}.wav",
            "cached": False,
        }

    # Optional Edge-TTS fallback if Piper missing or edge explicitly requested
    from services.api.app.tts_service import VOICE_PROFILES, get_snippet_audio_paths, synthesize_cached_audio
    mp3_path, mp3_meta_path = get_snippet_audio_paths("female", spoken_text)
    loop = asyncio.new_event_loop()
    try:
        out_mp3, mp3_meta = loop.run_until_complete(synthesize_cached_audio(spoken_text, "female", mp3_path, mp3_meta_path))
    finally:
        loop.close()
    # Serve fallback audio through the same file-scoped ticket route, not forbidden /storage/audio.
    edge_path = cache_dir / f"{key}-edge.mp3"
    if not edge_path.is_file():
        with tempfile.NamedTemporaryFile(dir=cache_dir, suffix=".tmp", delete=False) as temp:
            temp_path = Path(temp.name)
        try:
            shutil.copyfile(out_mp3, temp_path)
            os.replace(temp_path, edge_path)
        finally:
            temp_path.unlink(missing_ok=True)
    return {
        "backend": "edge_tts",
        "voice_id": VOICE_PROFILES["female"]["id"],
        "tl_v": TIMELINE_VERSION,
        "rate": eff_rate,
        "duration_sec": float(mp3_meta.get("duration_sec") or 0.0),
        "original_text": orig_text,
        "spoken_text": spoken_text,
        "viseme_timeline": [],
        "rms_envelope": [],
        "chunks": mp3_meta.get("chunks") or [],
        "sync": "audio_energy",
        "wav_path": str(edge_path),
        "audio_url": f"/api/v1/avatar/tts/{edge_path.name}",
        "synth_ms": round((time.perf_counter() - t0) * 1000, 1),
        "cached": False,
    }
