"""Verified YouTube engineering & construction video references mapped cleanly across all 45 textbook simulations."""
from __future__ import annotations

from typing import Any


def _yt(video_id: str, title: str, channel: str, note: str) -> dict[str, str]:
    return {
        "video_id": video_id,
        "title": title,
        "channel": channel,
        "note": note,
        "watch_url": f"https://www.youtube.com/watch?v={video_id}",
        "embed_url": f"https://www.youtube-nocookie.com/embed/{video_id}?rel=0&loop=1&playlist={video_id}",
    }


# Every entry below was verified live via https://www.youtube.com/oembed
YT_CATALOG: dict[str, dict[str, str]] = {
    "bauer_kelly": _yt(
        "z8OtgGrfDrA",
        "Bauer BG System - Kelly Drilling System",
        "Tecmaco / BAUER Maschinen",
        "Nguyên lý khoan cọc nhồi cần Kelly ống lồng, ống vách & gầu khoan thực tế",
    ),
    "bauer_fdp": _yt(
        "Oj9jg1wgVOI",
        "Full Displacement Pile Drilling (FDP) | BAUER Maschinen GmbH",
        "BAUER Group",
        "Thi công cọc khoan ép đất toàn phần không lấy đất lên",
    ),
    "bauer_cfa": _yt(
        "0Dx3DNTOhrU",
        "BAUER Continuous Flight Auger (CFA) Secant Pile Wall",
        "BAUER Group",
        "Khoan guồng xoắn liên tục & cọc giao nhau tường vây",
    ),
    "keller_micropiles": _yt(
        "zog-2SMwyRg",
        "3D Animation | Micropiles | Keller",
        "Keller Group",
        "Hoạt cảnh 3D thi công cọc khoan nhỏ & neo truyền tải trọng xuống tầng đá",
    ),
    "keller_pvd": _yt(
        "KCx_0F1uEEE",
        "Prefabricated Vertical Drains (PVD) Animation | Keller",
        "Keller Group",
        "Hoạt cảnh 3D thiết bị cắm bấc thấm PVD, lớp đệm cát & gia tải cố kết",
    ),
    "menard_pvd": _yt(
        "i_wxtkh5Tww",
        "Menard Techniques - Vertical Drains",
        "Menard",
        "Nguyên lý thoát nước đứng rút ngắn đường thấm và gia tải nền yếu",
    ),
    "sunzo_vacuum": _yt(
        "vJPciy_dYac",
        "Prefabricated Vertical Drains (PVD) & Vacuum Consolidation",
        "SUNZO GROUP",
        "Thi công thực tế bấc thấm kết hợp hệ ống lọc & bơm chân không màng kín khí",
    ),
    "keller_dyn": _yt(
        "zaFGSyiBOng",
        "Dynamic Compaction Animation | Keller",
        "Keller Group",
        "Cần trục thả búa đầm nặng 15–40T tạo hố nén chặt nền đất yếu theo từng lượt",
    ),
    "menard_dyn": _yt(
        "s-wKyiUar64",
        "[Menard USA] Dynamic Compaction Animation",
        "Menard",
        "Mô phỏng 3D đầm nện sâu năng lượng cao và hiệu ứng lún chặt tầng đất",
    ),
    "keller_vibro_comp": _yt(
        "w9N8hmGhstw",
        "Vibro Compaction Animation | Keller",
        "Keller Group",
        "Đầu đầm chấn động sâu Vibroflot & tia nước xói đầm chặt tầng cát rời",
    ),
    "keller_vibro_repl": _yt(
        "vDe6Y8RoBIE",
        "Vibro Replacement (Stone Columns) Animation | Keller",
        "Keller Group",
        "Hạ đầu rung kết hợp cấp bù cát/đá dăm tạo cọc cát/cọc đá đầm chặt",
    ),
    "keller_dsm": _yt(
        "66aHW7a5tVw",
        "3D Animation | Wet Soil Mixing | Keller",
        "Keller Group",
        "Khoan trộn sâu cơ học phun vữa xi măng tạo cọc xi măng đất CDM/DSM",
    ),
    "menard_dsm": _yt(
        "RPjIomlOrAI",
        "Menard Techniques - Soil Mixing",
        "Menard",
        "Quy trình cần trộn xoắn trộn đất tại chỗ với vữa xi măng",
    ),
    "keller_jet": _yt(
        "He11iIEwvto",
        "3D Animation | Jet Grouting | Keller",
        "Keller Group",
        "Khoan phụt vữa áp lực cao (Jet Grouting) tạo trụ đất xi măng",
    ),
    "menard_jet": _yt(
        "c7LL6VjnNhA",
        "Menard Techniques - Jet Grouting",
        "Menard",
        "Nguyên lý tia phun cao áp cắt đất và hình thành cọc soilcrete",
    ),
    "keller_permeation": _yt(
        "dWhTRWnNYaE",
        "Permeation Grouting Animation | Keller",
        "Keller Group",
        "Phụt vữa thấm lấp khe nứt / lỗ rỗng tầng cát sỏi tạo màn chống thấm",
    ),
    "keller_compaction_grout": _yt(
        "84d_ZhC0X38",
        "Compaction Grouting Animation | Keller",
        "Keller Group",
        "Phụt vữa áp lực cao từng phân đoạn tạo bầu vữa ép chặt nền",
    ),
    "bauer_dwall": _yt(
        "4-O7iaNFNEo",
        "BAUER Group – Diaphragm Wall Method: Cut-off Wall",
        "BAUER Group",
        "Thi công tường hào Bentonite / tường vây Barrette bằng gầu ngoạm thủy lực",
    ),
    "slurry_dwall": _yt(
        "MLDH6yZCPEU",
        "Slurry Wall / Diaphragm Wall Construction",
        "Engineering & Architecture",
        "Trình tự đào hào dưới dung dịch giữ thành Bentonite, hạ lồng thép & đổ tremie",
    ),
    "sunward_press": _yt(
        "azQMMyAkURk",
        "Hydraulic Static Pile Driver Assembly & Pressing Operation",
        "The Engineering Spectacle / Sunward",
        "Máy ép cọc tĩnh thủy lực tự hành ZYJ: chân đi, đối trọng và ngàm kẹp ép cọc",
    ),
    "beiyi_press": _yt(
        "WT4s6l72qEo",
        "Hydraulic Static Pile Pressing Square Concrete Piles",
        "BeiYi Machinery",
        "Quy trình ép tĩnh cọc bê tông vuông thực tế ngoài công trường",
    ),
    "michels_sheet": _yt(
        "s_PJn6Ls99M",
        "Sheet Piles Construction Animation",
        "Michels Corporation",
        "Hạ tường cừ thép Larsen chắn giữ hố móng và bảo vệ công trình lân cận",
    ),
    "keller_anchor": _yt(
        "aEdIfrA6q9Q",
        "Ground Anchors Animation | Keller",
        "Keller Group",
        "Khoan tạo lỗ neo xiên, bơm vữa bầu neo và căng kéo ứng suất trước",
    ),
    "keller_excav": _yt(
        "GXVOf-t6lEU",
        "Excavation Support Solutions | Keller",
        "Keller Group",
        "Tổng quan các biện pháp bảo vệ hố móng sâu đô thị, chống thấm & neo giữ",
    ),
    "plaxis_excav": _yt(
        "esPMBYc82uM",
        "PLAXIS 2D Staged Excavation: Sheet Pile Wall & Strut",
        "Engineer Hunter",
        "Minh họa phân tích từng giai đoạn đào hố móng có cừ và thanh chống trong PLAXIS",
    ),
    "plaxis_dyn": _yt(
        "d-sFqlCSs2A",
        "PLAXIS 3D Dynamic Analysis of Pile Driving",
        "PLAXIS Geotechnical Analysis",
        "Phân tích 3D ảnh hưởng dao động thi công cọc tới công trình lân cận",
    ),
}


def get_youtube_refs_for_simulation(slug: str, chapter_number: int | None = None) -> list[dict[str, Any]]:
    """Return 1-2 verified official YouTube engineering animations/footages relevant to a simulation."""
    s = slug.lower()
    if "jet-grout" in s:
        return [YT_CATALOG["keller_jet"], YT_CATALOG["menard_jet"]]
    if "dsm" in s or "soil-cement" in s:
        return [YT_CATALOG["keller_dsm"], YT_CATALOG["menard_dsm"]]
    if "vacuum" in s:
        return [YT_CATALOG["sunzo_vacuum"], YT_CATALOG["keller_pvd"]]
    if "pvd" in s:
        return [YT_CATALOG["keller_pvd"], YT_CATALOG["menard_pvd"]]
    if "dynamic-compaction" in s:
        return [YT_CATALOG["keller_dyn"], YT_CATALOG["menard_dyn"]]
    if "vibro" in s or "sand-piles" in s:
        return [YT_CATALOG["keller_vibro_repl"], YT_CATALOG["keller_vibro_comp"]]
    if "surface-compaction" in s or "replacement" in s or "bamboo" in s or "other-soft" in s:
        return [YT_CATALOG["keller_dyn"], YT_CATALOG["keller_vibro_comp"]]
    if "bentonite" in s or "barrette" in s:
        return [YT_CATALOG["bauer_dwall"], YT_CATALOG["slurry_dwall"]]
    if "grout" in s or "sleeve" in s or "ch3" in s:
        return [YT_CATALOG["keller_permeation"], YT_CATALOG["keller_compaction_grout"]]
    if "static-pile-pressing" in s:
        return [YT_CATALOG["sunward_press"], YT_CATALOG["beiyi_press"]]
    if "vibratory-pile" in s or "driven-precast" in s or "precast-driven" in s or "steel-pile" in s or "lifting" in s:
        return [YT_CATALOG["plaxis_dyn"], YT_CATALOG["beiyi_press"]]
    if "bored-pile" in s:
        return [YT_CATALOG["bauer_kelly"], YT_CATALOG["bauer_cfa"]]
    if "larsen" in s or "prestressed" in s:
        return [YT_CATALOG["michels_sheet"], YT_CATALOG["keller_excav"]]
    if "anchor" in s:
        return [YT_CATALOG["keller_anchor"], YT_CATALOG["keller_excav"]]
    if "deep-excavation" in s or "topdown" in s or "open-cut" in s or "sealing-plug" in s or "ch5" in s:
        return [YT_CATALOG["keller_excav"], YT_CATALOG["plaxis_excav"]]
    if "plaxis" in s:
        return [YT_CATALOG["plaxis_excav"], YT_CATALOG["plaxis_dyn"]]
    if "bim4d" in s or "iot" in s or "ch6" in s:
        return [YT_CATALOG["plaxis_dyn"], YT_CATALOG["bauer_dwall"]]
    if chapter_number == 1:
        return [YT_CATALOG["bauer_kelly"], YT_CATALOG["keller_micropiles"]]
    return [YT_CATALOG["keller_excav"]]
