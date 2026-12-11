"""Vietnamese Neural Text-to-Speech synthesis & file caching service for TLU SmartBook Studio."""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
from pathlib import Path
import re
import unicodedata
from typing import Any

from .config import settings

VOICE_PROFILES: dict[str, dict[str, str]] = {
    "female": {
        "id": "vi-VN-HoaiMyNeural",
        "label": "Giọng nữ (Hoài My)",
        "lang": "vi-VN",
    },
    "male": {
        "id": "vi-VN-NamMinhNeural",
        "label": "Giọng nam (Nam Minh)",
        "lang": "vi-VN",
    },
}

_SYNTH_LOCKS: dict[str, asyncio.Lock] = {}


class TTSUnavailableError(RuntimeError):
    """Raised when online edge-tts synthesis is unreachable and no local cache exists."""


def _get_lock(key: str) -> asyncio.Lock:
    lock = _SYNTH_LOCKS.get(key)
    if lock is None:
        lock = asyncio.Lock()
        _SYNTH_LOCKS[key] = lock
    return lock


def normalize_text_for_tts(raw_text: str, printed_page: int | None = None) -> str:
    """Clean textbook page text into natural spoken Vietnamese while keeping original meaning."""
    # Expand power units before NFKC (since NFKC folds superscripts ²/³ -> 2/3)
    pre = unicodedata.normalize("NFC", raw_text or "").replace("\r\n", "\n").replace("\r", "\n")
    pre = re.sub(r"kN\s*/\s*m(?:³|3)", " ki-lô-niu-tơn trên mét khối ", pre)
    pre = re.sub(r"kN\s*/\s*m(?:²|2)", " ki-lô-niu-tơn trên mét vuông ", pre)
    pre = pre.replace("\uf06d", " mi-crô ")
    # NFKC converts mathematical italic/bold Unicode glyphs (𝐶, 𝑛, 𝐷...) to standard BMP ASCII
    text = unicodedata.normalize("NFKC", pre)
    # Strip Private Use Area & non-BMP glyphs that cause SSML drops; repair common '?' OCR glyphs in diagrams
    text = text.replace("M?n", "Mịn").replace("m?n", "mịn")
    text = "".join(
        ch for ch in text
        if (ch == "\n" or ord(ch) >= 32) and ord(ch) <= 0xFFFF and unicodedata.category(ch) not in ("Co", "Cs")
    )
    lines = [ln.strip() for ln in text.split("\n")]

    # Drop isolated printed page number line at the top or bottom of PDF extraction
    if lines and re.fullmatch(r"\d{1,4}", lines[0]):
        if printed_page is None or lines[0] == str(printed_page):
            lines = lines[1:]
    if lines and re.fullmatch(r"\d{1,4}", lines[-1]):
        if printed_page is None or lines[-1] == str(printed_page):
            lines = lines[:-1]

    # Rebuild paragraphs smoothly: preserve headings, captions, and bullets as sentence pauses
    rebuilt: list[str] = []
    for ln in lines:
        if not ln:
            continue
        # Skip raw diagram axis tick numbers (isolated standalone numeric strings on their own line)
        if re.fullmatch(r"(?:[\d\.\,]+\s*)+", ln):
            continue
        is_heading_or_item = bool(
            re.match(r"^(Chương\s+\d+|Hình\s+\d+[\.\-]\d+|Bảng\s+\d+[\.\-]\d+|\d+(?:\.\d+){1,4}\.?|[•\-\*▪◦])", ln, re.I)
        )
        ln = re.sub(r"^[•▪◦\*]+\s*", "", ln)
        if not rebuilt:
            rebuilt.append(ln)
            continue

        prev = rebuilt[-1]
        ends_sentence = bool(re.search(r"[\.\!\?\:\;…]$", prev))
        if is_heading_or_item:
            if not ends_sentence:
                rebuilt[-1] = prev + "."
            rebuilt.append(ln)
        elif ends_sentence or len(prev) < 60:
            if not ends_sentence and re.match(r"^[A-ZĐÂĂÊÔƠƯ]", ln) and len(prev.split()) <= 10:
                rebuilt[-1] = prev + "."
                rebuilt.append(ln)
            else:
                rebuilt[-1] = prev + " " + ln
        else:
            rebuilt[-1] = prev + " " + ln

    joined = "\n".join(rebuilt)
    # Expand common engineering units and symbols cleanly into Vietnamese speech
    replacements: list[tuple[str, str]] = [
        (r"\bHình\s+(\d+)\.(\d+)", r"Hình \1 chấm \2"),
        (r"\bBảng\s+(\d+)\.(\d+)", r"Bảng \1 chấm \2"),
        (r"kN\s*/\s*m(?:³|3)", " ki-lô-niu-tơn trên mét khối "),
        (r"kN\s*/\s*m(?:²|2)", " ki-lô-niu-tơn trên mét vuông "),
        (r"\bMPa\b", " mê-ga-pát-can "),
        (r"\bkPa\b", " ki-lô-pát-can "),
        (r"\bkN\b", " ki-lô-niu-tơn "),
        (r"(\d+(?:[.,]\d+)?)\s*mm\b", r"\1 mi-li-mét"),
        (r"(\d+(?:[.,]\d+)?)\s*cm\b", r"\1 xăng-ti-mét"),
        (r"(\d+(?:[.,]\d+)?)\s*km\b", r"\1 ki-lô-mét"),
        (r"(\d+(?:[.,]\d+)?)\s*%", r"\1 phần trăm"),
        (r"\s*±\s*", " cộng trừ "),
        (r"\s*≥\s*", " lớn hơn hoặc bằng "),
        (r"\s*≤\s*", " nhỏ hơn hoặc bằng "),
        (r"\s*≈\s*", " xấp xỉ "),
        (r"\s*<\s*", " nhỏ hơn "),
        (r"\s*>\s*", " lớn hơn "),
        (r"°C", " độ C"),
        (r"°", " độ "),
    ]
    for pat, repl in replacements:
        joined = re.sub(pat, repl, joined)

    joined = re.sub(r"[ \t]+", " ", joined)
    joined = re.sub(r"\n+", " ", joined).strip()

    if len(joined) < 8:
        return "Trang này chủ yếu hiển thị hình vẽ hoặc bảng số liệu minh họa. Bạn có thể bấm trực tiếp vào hình để xem mô hình 3D tương tác."
    return joined


def estimate_chunks_without_timing(text: str) -> list[dict[str, Any]]:
    """Fallback sentence chunk split with estimated timing for offline browser TTS."""
    raw_parts = [p.strip() for p in re.split(r"(?<=[\.\!\?\:\;…])\s+", text) if p.strip()]
    if not raw_parts:
        raw_parts = [text]
    chunks: list[dict[str, Any]] = []
    cur_t = 0.0
    for idx, part in enumerate(raw_parts):
        # ~13 Vietnamese characters per second average natural speed
        dur = max(1.2, round(len(part) / 13.5, 2))
        chunks.append({
            "index": idx,
            "text": part,
            "start_sec": round(cur_t, 3),
            "end_sec": round(cur_t + dur, 3),
        })
        cur_t += dur
    return chunks


def get_page_audio_paths(book_slug: str, version_id: str, voice_key: str, pdf_page_index: int) -> tuple[Path, Path]:
    safe_slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", book_slug or "book")
    ver_tag = re.sub(r"[^a-zA-Z0-9_-]+", "", (version_id or "v1")[:8]) or "v1"
    base_dir = settings.storage_path / "audio" / safe_slug / ver_tag / voice_key
    base_dir.mkdir(parents=True, exist_ok=True)
    stem = f"page_{pdf_page_index:04d}"
    return base_dir / f"{stem}.mp3", base_dir / f"{stem}.json"


def get_snippet_audio_paths(voice_key: str, normalized_text: str) -> tuple[Path, Path]:
    base_dir = settings.storage_path / "audio" / "_snippets" / voice_key
    base_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(f"{voice_key}:{normalized_text}".encode("utf-8")).hexdigest()[:24]
    return base_dir / f"snip_{digest}.mp3", base_dir / f"snip_{digest}.json"


def read_cached_audio_meta(mp3_path: Path, meta_path: Path) -> dict[str, Any] | None:
    if not mp3_path.is_file() or mp3_path.stat().st_size < 800:
        return None
    if meta_path.is_file():
        try:
            return json.loads(meta_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"duration_sec": 0.0, "chunks": []}


def _group_sentences_for_synthesis(text: str, max_chars: int = 280, max_sentences: int = 5) -> list[str]:
    """Split normalized text into small sentence groups so edge-tts streams quickly and reliably."""
    sentences = [s.strip() for s in re.split(r"(?<=[\.\!\?\:\;…])\s+", text) if s.strip()]
    if not sentences:
        return [text] if text else []
    groups: list[str] = []
    cur = ""
    sent_cnt = 0
    for sent in sentences:
        if cur and (len(cur) + 1 + len(sent) > max_chars or sent_cnt >= max_sentences):
            groups.append(cur)
            cur = sent
            sent_cnt = 1
        else:
            cur = f"{cur} {sent}".strip() if cur else sent
            sent_cnt += 1
    if cur:
        groups.append(cur)
    # Safeguard single huge unpunctuated line
    final_groups: list[str] = []
    for g in groups:
        if len(g) <= max_chars + 120:
            final_groups.append(g)
        else:
            words = g.split()
            buf = ""
            for w in words:
                if buf and len(buf) + 1 + len(w) > max_chars:
                    final_groups.append(buf)
                    buf = w
                else:
                    buf = f"{buf} {w}".strip() if buf else w
            if buf:
                final_groups.append(buf)
    return final_groups


async def _synthesize_single_group(
    group_text: str,
    voice_id: str,
    sem: asyncio.Semaphore,
    edge_tts_mod: Any,
) -> tuple[bytes, list[dict[str, Any]]]:
    """Synthesize a single <=360 char group with retry and strict per-chunk timeout."""
    for attempt in range(2):
        seg_bytes = bytearray()
        seg_chunks: list[dict[str, Any]] = []
        try:
            async with sem:
                async def _collect() -> None:
                    comm = edge_tts_mod.Communicate(group_text, voice_id, boundary="SentenceBoundary")
                    async for item in comm.stream():
                        itype = item.get("type")
                        if itype == "audio":
                            data = item.get("data")
                            if data:
                                seg_bytes.extend(data)
                        elif itype in ("SentenceBoundary", "WordBoundary"):
                            off_sec = float(item.get("offset", 0)) / 1e7
                            dur_sec = float(item.get("duration", 0)) / 1e7
                            txt = str(item.get("text") or "").strip()
                            if txt:
                                seg_chunks.append({
                                    "text": txt,
                                    "start_sec": off_sec,
                                    "end_sec": off_sec + dur_sec,
                                })

                await asyncio.wait_for(_collect(), timeout=25.0)
            if len(seg_bytes) >= 200:
                return bytes(seg_bytes), seg_chunks
        except Exception as exc:
            if attempt == 1:
                raise TTSUnavailableError(f"Không thể kết nối dịch vụ đọc giọng nói trực tuyến: {exc}") from exc
            await asyncio.sleep(0.6)
    raise TTSUnavailableError("Tệp âm thanh tổng hợp rỗng.")


async def synthesize_cached_audio(
    text: str,
    voice_key: str,
    mp3_path: Path,
    meta_path: Path,
) -> tuple[Path, dict[str, Any]]:
    """Synthesize Vietnamese neural MP3 + exact SentenceBoundary timings via parallel edge-tts groups, cached atomically."""
    if voice_key not in VOICE_PROFILES:
        raise ValueError(f"Unsupported voice_key: {voice_key}")

    cached_meta = read_cached_audio_meta(mp3_path, meta_path)
    if cached_meta is not None:
        return mp3_path, cached_meta

    lock = _get_lock(str(mp3_path))
    async with lock:
        cached_meta = read_cached_audio_meta(mp3_path, meta_path)
        if cached_meta is not None:
            return mp3_path, cached_meta

        try:
            import edge_tts  # type: ignore
        except ImportError as exc:
            raise TTSUnavailableError("Chưa cài đặt gói edge-tts trong môi trường Python.") from exc

        voice_id = VOICE_PROFILES[voice_key]["id"]
        tmp_mp3 = mp3_path.with_suffix(".mp3.tmp")
        tmp_meta = meta_path.with_suffix(".json.tmp")
        groups = _group_sentences_for_synthesis(text, max_chars=280, max_sentences=5)
        sem = asyncio.Semaphore(3)

        raw_results = await asyncio.gather(
            *(_synthesize_single_group(g, voice_id, sem, edge_tts) for g in groups),
            return_exceptions=True,
        )
        ok_pairs = [
            (g_text, res)
            for g_text, res in zip(groups, raw_results)
            if not isinstance(res, BaseException)
        ]
        if not ok_pairs:
            first_err = next((r for r in raw_results if isinstance(r, BaseException)), None)
            raise TTSUnavailableError(f"Không thể kết nối dịch vụ đọc giọng nói trực tuyến: {first_err}")

        audio_bytes = bytearray()
        chunks: list[dict[str, Any]] = []
        base_offset = 0.0
        for g_text, (seg_data, seg_chunks) in ok_pairs:
            audio_bytes.extend(seg_data)
            # edge-tts always outputs 24kHz 48kbps mono CBR MP3 -> exact 6000 bytes/sec
            seg_dur = len(seg_data) / 6000.0
            if seg_chunks:
                for sc in seg_chunks:
                    chunks.append({
                        "index": len(chunks),
                        "text": sc["text"],
                        "start_sec": round(base_offset + sc["start_sec"], 3),
                        "end_sec": round(base_offset + sc["end_sec"], 3),
                    })
            else:
                chunks.append({
                    "index": len(chunks),
                    "text": g_text,
                    "start_sec": round(base_offset, 3),
                    "end_sec": round(base_offset + seg_dur, 3),
                })
            base_offset += seg_dur

        if len(audio_bytes) < 500:
            raise TTSUnavailableError("Tệp âm thanh tổng hợp rỗng.")

        tmp_mp3.write_bytes(bytes(audio_bytes))
        os.replace(tmp_mp3, mp3_path)

        total_dur = round(base_offset, 3)
        if not chunks:
            chunks = estimate_chunks_without_timing(text)

        meta_obj = {
            "voice_key": voice_key,
            "voice_id": voice_id,
            "normalized_text": text,
            "duration_sec": total_dur,
            "chunks": chunks,
        }
        tmp_meta.write_text(json.dumps(meta_obj, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp_meta, meta_path)
        return mp3_path, meta_obj
