"""Vietnamese Geotechnical & University Pronunciation Normalizer.

Strictly preserves `original_text` untouched while producing clean `spoken_text`
from `tts_pronunciation_dictionary.json`.
"""
from __future__ import annotations

import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any

DICT_PATH = Path(__file__).resolve().parent / "tts_pronunciation_dictionary.json"

_DIGITS = ["không", "một", "hai", "ba", "bốn", "năm", "sáu", "bảy", "tám", "chín"]


@lru_cache(maxsize=1)
def load_pronunciation_dictionary() -> dict[str, Any]:
    if not DICT_PATH.is_file():
        return {"acronyms": {}, "units": {}, "symbols": {}}
    return json.loads(DICT_PATH.read_text(encoding="utf-8"))


def _three_digits_vi(n: int, full: bool = False) -> str:
    hundreds = n // 100
    tens = (n % 100) // 10
    ones = n % 10
    parts: list[str] = []
    if hundreds > 0 or full:
        parts.append(_DIGITS[hundreds] + " trăm")
    if tens == 0:
        if ones > 0 and (hundreds > 0 or full):
            parts.append("linh " + _DIGITS[ones])
        elif ones > 0:
            parts.append(_DIGITS[ones])
    elif tens == 1:
        parts.append("mười")
        if ones == 5:
            parts.append("lăm")
        elif ones > 0:
            parts.append(_DIGITS[ones])
    else:
        parts.append(_DIGITS[tens] + " mươi")
        if ones == 1:
            parts.append("mốt")
        elif ones == 4:
            parts.append("tư")
        elif ones == 5:
            parts.append("lăm")
        elif ones > 0:
            parts.append(_DIGITS[ones])
    return " ".join(parts)


def num_to_vi(n: int) -> str:
    if n < 0:
        return "âm " + num_to_vi(-n)
    if n == 0:
        return "không"
    units = ["", "nghìn", "triệu", "tỷ", "nghìn tỷ"]
    groups: list[int] = []
    while n > 0:
        groups.append(n % 1000)
        n //= 1000
    parts: list[str] = []
    for idx in range(len(groups) - 1, -1, -1):
        g = groups[idx]
        if g == 0:
            continue
        full = idx < len(groups) - 1
        chunk = _three_digits_vi(g, full=full)
        unit = units[idx] if idx < len(units) else ""
        parts.append(f"{chunk} {unit}".strip())
    return " ".join(parts)


def normalize_for_speech(original_text: str, *, printed_page: int | None = None) -> tuple[str, str]:
    """Return `(original_text, spoken_text)` without ever mutating original textbook content."""
    orig = original_text or ""
    d = load_pronunciation_dictionary()
    acronyms: dict[str, str] = d.get("acronyms", {})
    units: dict[str, str] = d.get("units", {})
    symbols: dict[str, str] = d.get("symbols", {})

    pre = unicodedata.normalize("NFC", orig).replace("\r\n", "\n").replace("\r", "\n")
    # Expand power units before NFKC so superscripts ²/³ remain unambiguous
    pre = re.sub(r"kN\s*/\s*m(?:³|3)", " ki lô niu tơn trên mét khối ", pre)
    pre = re.sub(r"kN\s*/\s*m(?:²|2)", " ki lô niu tơn trên mét vuông ", pre)
    pre = re.sub(r"\bm³\b", " mét khối ", pre)
    pre = re.sub(r"\bm²\b", " mét vuông ", pre)
    pre = pre.replace("\uf06d", " mi crô ")

    text = unicodedata.normalize("NFKC", pre)
    text = text.replace("M?n", "Mịn").replace("m?n", "mịn")
    text = "".join(
        ch for ch in text
        if (ch == "\n" or ord(ch) >= 32) and ord(ch) <= 0xFFFF and unicodedata.category(ch) not in ("Co", "Cs")
    )

    lines = [ln.strip() for ln in text.split("\n")]
    if lines and re.fullmatch(r"\d{1,4}", lines[0]):
        if printed_page is None or lines[0] == str(printed_page):
            lines = lines[1:]
    if lines and re.fullmatch(r"\d{1,4}", lines[-1]):
        if printed_page is None or lines[-1] == str(printed_page):
            lines = lines[:-1]

    rebuilt: list[str] = []
    for ln in lines:
        if not ln or re.fullmatch(r"(?:[\d\.\,]+\s*)+", ln):
            continue
        is_heading = bool(
            re.match(r"^(Chương\s+\d+|Hình\s+\d+[\.\-]\d+|Bảng\s+\d+[\.\-]\d+|\d+(?:\.\d+){1,4}\.?|[•\-\*▪◦])", ln, re.I)
        )
        ln = re.sub(r"^[•▪◦\*]+\s*", "", ln)
        if not rebuilt:
            rebuilt.append(ln)
        else:
            prev = rebuilt[-1]
            ends = bool(re.search(r"[\.\!\?\:\;…]$", prev))
            if is_heading:
                if not ends:
                    rebuilt[-1] = prev + "."
                rebuilt.append(ln)
            else:
                rebuilt[-1] = prev + " " + ln

    s = " ".join(rebuilt)
    # Chapter/section/figure/table refs
    s = re.sub(r"\bHình\s+(\d+)\.(\d+)([a-z]?)", lambda m: f"Hình {m.group(1)} chấm {m.group(2)}" + (f" {m.group(3)}" if m.group(3) else ""), s)
    s = re.sub(r"\bBảng\s+(\d+)\.(\d+)", r"Bảng \1 chấm \2", s)
    s = re.sub(r"\bMục\s+(\d+)\.(\d+)(?:\.(\d+))?(?:\.(\d+))?", lambda m: f"Mục {m.group(1)} chấm {m.group(2)}" + (f" chấm {m.group(3)}" if m.group(3) else "") + (f" chấm {m.group(4)}" if m.group(4) else ""), s)
    s = re.sub(r"\bB([1-6])\s*:", lambda m: f"Bước {num_to_vi(int(m.group(1)))}:", s)

    # Geotechnical shorthand formulas & ratios
    s = s.replace("->", " sang ")
    s = re.sub(r"\b0,21\s*L\b", "không phẩy hai mốt lần chiều dài cọc", s)
    s = re.sub(r"\bP_đt\b", "tải trọng đối trọng", s)
    s = re.sub(r"\bP_ep\s*max\b", "lực ép cực đại", s)
    s = re.sub(r"\bγd\s*/\s*γdmax\b", "dung trọng khô thực tế trên dung trọng khô lớn nhất", s)
    s = re.sub(r"\bγdmax\b", "dung trọng khô lớn nhất", s)
    s = re.sub(r"\bγd\b", "dung trọng khô", s)
    s = re.sub(r"\bcu\b", "lực dính không thoát nước xê u", s)
    s = re.sub(r"\bK0\b", "hệ số áp lực ngang ca không", s)
    s = re.sub(r"\bP0\b", "áp lực ban đầu pê không", s)
    s = re.sub(r"\bQs\b", "ma sát thành quy ét", s)
    s = re.sub(r"\bQp\b", "sức kháng mũi quy pê", s)
    s = re.sub(r"\bΔH\b", "chênh lệch cột áp đen ta hát", s)
    s = re.sub(r"\b1\s*:\s*m\b", "một trên mờ", s)
    s = re.sub(r"\bB([12])\b", lambda m: f"hầm bê {num_to_vi(int(m.group(1)))}", s)
    s = re.sub(r"\bC([12])\b", lambda m: f"đoạn xê {num_to_vi(int(m.group(1)))}", s)
    s = re.sub(r"\bBT\b", "bê tông", s)
    s = re.sub(r"\bXM\b", "xi măng", s)

    # Diameter & pipe specs like D800, D1000, Ø20 (avoid duplicating preceding "đường kính")
    s = re.sub(r"(?:đường kính\s+)?\bD(\d{3,4})\b", lambda m: f"đường kính {num_to_vi(int(m.group(1)))} mi li mét", s, flags=re.I)
    s = re.sub(r"[Øø](\d+(?:[\.,]\d+)?)\s*m\b", lambda m: f"đường kính {m.group(1)} mét", s)
    s = re.sub(r"[Øø](\d{1,3})\b", lambda m: f"phi {num_to_vi(int(m.group(1)))}", s)

    # Units (longest key first)
    for u_key in sorted(units.keys(), key=len, reverse=True):
        u_spoken = units[u_key]
        if u_key.isalnum() or "/" in u_key:
            s = re.sub(rf"(?<=\d)\s*{re.escape(u_key)}\b|\b{re.escape(u_key)}\b", f" {u_spoken} ", s)
        else:
            s = s.replace(u_key, f" {u_spoken} ")

    # Standalone meter unit ("2 m", "0,5 m", "-2,20 m") & numeric ranges ("20–30")
    s = re.sub(r"(?<=\d)\s*m\b(?![a-zA-Z0-9³²])", " mét", s)
    s = re.sub(r"(\d+(?:[,\.]\d+)?)\s*[–\-~]\s*(\d+(?:[,\.]\d+)?)", r"\1 đến \2", s)

    # Mathematical & engineering symbols
    for sym, spoken in symbols.items():
        if sym in s:
            s = s.replace(sym, f" {spoken} ")

    # Engineering acronyms (preserve whole word match)
    for acr in sorted(acronyms.keys(), key=len, reverse=True):
        spoken = acronyms[acr]
        s = re.sub(rf"(?<!\w){re.escape(acr)}(?!\w)", f" {spoken} ", s)

    # Slashes between non-digit words (e.g. cát/đá -> cát, đá)
    s = re.sub(r"(?<=[^\d\s])/(?=[^\d\s])", ", ", s)

    # Decimal numbers e.g. 0.85 or 1,5
    s = re.sub(
        r"\b(\d+)[,\.](\d+)\b",
        lambda m: f"{num_to_vi(int(m.group(1)))} phẩy {num_to_vi(int(m.group(2)))}",
        s,
    )
    # Remaining integers up to 6 digits
    s = re.sub(r"\b(\d{1,6})\b", lambda m: num_to_vi(int(m.group(1))), s)

    s = re.sub(r"\s+", " ", s).strip()
    if len(s) < 6:
        s = "Trang này chủ yếu hiển thị hình vẽ hoặc bảng số liệu minh họa."
    return orig, s
