"""Exam-prep engine: grounded auto-generated practice items, mind-map drafts and extractive answers.

Everything here is derived from the textbook's own text/glossary stored in the DB. Items are explicitly
labelled as auto-generated practice material (separate from the original review questions) and always
carry a source page so learners can verify. No answers to the textbook's original review questions are produced.
"""
from __future__ import annotations

import random
import re
from typing import Any

from sqlalchemy.orm import Session

from services.api.app.models import BookVersion, Chapter, Equation, GlossaryTerm, Page, Section, Simulation
from services.knowledge_engine.assistant import normalize_vi, search_book_content

SENT_SPLIT = re.compile(r"(?<=[\.;:!?])\s+(?=[A-ZÀ-Ỵ0-9\-\(])")


def _clean(text: str) -> str:
    t = re.sub(r"\s+", " ", text or "").strip()
    return t


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in SENT_SPLIT.split(_clean(text)) if s.strip()]


def key_sentences(text: str, terms: list[str], limit: int = 3, min_len: int = 40, max_len: int = 360) -> list[str]:
    """Return the most query-relevant verbatim sentences (never paraphrased)."""
    scored: list[tuple[int, int, str]] = []
    for idx, s in enumerate(split_sentences(text)):
        if not (min_len <= len(s) <= max_len):
            continue
        n = normalize_vi(s)
        score = sum(3 for t in terms if t in n)
        if score:
            scored.append((score, -idx, s))
    scored.sort(reverse=True)
    return [s for _, _, s in scored[:limit]]


def _chapter_page_map(db: Session, version_id: str) -> dict[str, int]:
    return {c.id: c.chapter_number for c in db.query(Chapter).filter(Chapter.book_version_id == version_id).all()}


def generate_exam_items(
    db: Session,
    book_id: str,
    chapter_number: int | None,
    count: int = 10,
    seed: int | None = None,
) -> list[dict[str, Any]]:
    """Build MCQ / true-false / cloze items strictly from glossary + verbatim sentences."""
    rng = random.Random(seed if seed is not None else random.randrange(1, 10**9))
    version = db.query(BookVersion).filter(BookVersion.book_id == book_id, BookVersion.is_current.is_(True)).first()
    if not version:
        return []
    ch_by_id = _chapter_page_map(db, version.id)
    ch_ranges = {
        c.chapter_number: (c.pdf_page_start, c.pdf_page_end)
        for c in db.query(Chapter).filter(Chapter.book_version_id == version.id).all()
    }

    def chapter_of(page_idx: int | None) -> int | None:
        if not page_idx:
            return None
        for num, (a, b) in ch_ranges.items():
            if a and b and a <= page_idx <= b:
                return num
        return None

    terms = [
        g for g in db.query(GlossaryTerm).filter(GlossaryTerm.book_id == book_id).all()
        if g.definition_vi and len(g.definition_vi) >= 25
    ]
    in_scope = [g for g in terms if chapter_number is None or chapter_of(g.pdf_page_index) in (chapter_number, None)]
    pool_terms = in_scope if len(in_scope) >= 4 else terms

    items: list[dict[str, Any]] = []

    def src(page: int | None) -> dict[str, Any]:
        return {"pdf_page_index": page, "chapter_number": chapter_of(page)}

    # 1) Definition -> term (MCQ)
    for g in pool_terms:
        others = [o for o in terms if o.id != g.id]
        if len(others) < 3:
            continue
        distract = rng.sample(others, 3)
        opts = [g.term_vi] + [d.term_vi for d in distract]
        rng.shuffle(opts)
        items.append({
            "kind": "mcq_term",
            "prompt": f"Thuật ngữ nào được giáo trình mô tả như sau: “{_clean(g.definition_vi)[:260]}”?",
            "options": opts,
            "answer_index": opts.index(g.term_vi),
            "explanation": f"Đáp án: **{g.term_vi}**. {_clean(g.definition_vi)[:300]}",
            "source": src(g.pdf_page_index),
        })

    # 2) Term -> definition true/false (swap definition for a false statement)
    for g in pool_terms:
        others = [o for o in terms if o.id != g.id and o.definition_vi]
        if not others:
            continue
        is_true = rng.random() < 0.5
        d = g if is_true else rng.choice(others)
        items.append({
            "kind": "true_false",
            "prompt": f"Đúng hay sai? “{g.term_vi}”: {_clean(d.definition_vi)[:240]}",
            "options": ["Đúng", "Sai"],
            "answer_index": 0 if is_true else 1,
            "explanation": (
                f"Mô tả này đúng với **{g.term_vi}**." if is_true
                else f"Mô tả này thuộc về **{d.term_vi}**, không phải **{g.term_vi}**. Định nghĩa đúng của {g.term_vi}: {_clean(g.definition_vi)[:240]}"
            ),
            "source": src(g.pdf_page_index),
        })

    # 3) Cloze from verbatim sentences: blank a glossary term that appears in the sentence
    page_q = db.query(Page).filter(Page.book_version_id == version.id)
    if chapter_number is not None and chapter_number in ch_ranges:
        a, b = ch_ranges[chapter_number]
        page_q = page_q.filter(Page.pdf_page_index >= a, Page.pdf_page_index <= b)
    pages = page_q.all()
    rng.shuffle(pages)
    term_norm = [(g, normalize_vi(g.term_vi)) for g in terms if 4 <= len(g.term_vi) <= 40]
    cloze_made = 0
    for pg in pages:
        if cloze_made >= max(6, count):
            break
        for sent in split_sentences(pg.text_content):
            if not (60 <= len(sent) <= 260) or sent.count("|") or re.search(r"\d{2,}\s*\d{2,}", sent):
                continue
            sn = normalize_vi(sent)
            hit = next(((g, tn) for g, tn in term_norm if tn in sn and len(tn) >= 4), None)
            if not hit:
                continue
            g, tn = hit
            m = re.search(re.escape(g.term_vi), sent, flags=re.I)
            if not m:
                continue
            blanked = sent[: m.start()] + "_____" + sent[m.end():]
            others = [o for o in terms if o.id != g.id]
            if len(others) < 3:
                continue
            distract = rng.sample(others, 3)
            opts = [g.term_vi.lower()] + [d.term_vi.lower() for d in distract]
            rng.shuffle(opts)
            items.append({
                "kind": "cloze",
                "prompt": f"Điền từ còn thiếu (trích nguyên văn giáo trình): “{blanked}”",
                "options": opts,
                "answer_index": opts.index(g.term_vi.lower()),
                "explanation": f"Câu gốc: “{sent}”",
                "source": src(pg.pdf_page_index),
            })
            cloze_made += 1
            break

    rng.shuffle(items)
    # balance kinds a bit
    by_kind: dict[str, list[dict[str, Any]]] = {}
    for it in items:
        by_kind.setdefault(it["kind"], []).append(it)
    picked: list[dict[str, Any]] = []
    while len(picked) < count and any(by_kind.values()):
        for k in list(by_kind):
            if by_kind[k] and len(picked) < count:
                picked.append(by_kind[k].pop())
    for i, it in enumerate(picked, 1):
        it["id"] = f"auto-{rng.randrange(10**8):08d}-{i}"
        it["auto_generated"] = True
        it["label"] = "Tự sinh từ nguyên văn/thuật ngữ giáo trình — chờ giảng viên kiểm duyệt"
    return picked


def layout_mind_map_nodes(
    nodes: list[dict[str, Any]],
    edges: list[dict[str, Any]],
    layout: str = "mindmap",
) -> list[dict[str, Any]]:
    """Assign clean non-overlapping (x, y) coordinates on a 1280x780 canvas."""
    if not nodes:
        return []
    by_id = {n["id"]: dict(n) for n in nodes}
    children: dict[str, list[str]] = {n["id"]: [] for n in nodes}
    has_parent: set[str] = set()
    for e in edges:
        u, v = e.get("from"), e.get("to")
        if u in by_id and v in by_id and v != u and v not in has_parent:
            children[u].append(v)
            has_parent.add(v)
    roots = [n["id"] for n in nodes if n["id"] not in has_parent]
    root_id = roots[0] if roots else nodes[0]["id"]

    def leaf_weight(nid: str) -> int:
        ch = children.get(nid, [])
        return 1 if not ch else sum(leaf_weight(c) for c in ch)

    if layout == "tree":
        by_id[root_id]["x"] = 130
        total_w = max(1, leaf_weight(root_id))
        canvas_h = max(680, total_w * 54)

        def place_tree(nid: str, depth: int, y_top: float, y_bot: float) -> None:
            by_id[nid]["x"] = round(130 + depth * 265)
            by_id[nid]["y"] = round((y_top + y_bot) / 2.0)
            ch = children.get(nid, [])
            if not ch:
                return
            w_sum = max(1, sum(leaf_weight(c) for c in ch))
            cur = y_top
            for c in ch:
                span = (y_bot - y_top) * (leaf_weight(c) / w_sum)
                place_tree(c, depth + 1, cur, cur + span)
                cur += span

        place_tree(root_id, 0, 50.0, float(canvas_h - 40))
    else:
        # Classic bilateral Mind Map: root centered, level-1 split evenly Left & Right
        lvl1 = children.get(root_id, [])
        right_l1 = lvl1[0::2]
        left_l1 = lvl1[1::2]
        max_leaves = max(
            sum(leaf_weight(c) for c in right_l1) or 1,
            sum(leaf_weight(c) for c in left_l1) or 1,
        )
        canvas_h = max(680, max_leaves * 62 + 100)
        cx, cy = 640, round(canvas_h / 2)
        by_id[root_id]["x"] = cx
        by_id[root_id]["y"] = cy

        def place_side(branch_ids: list[str], sign: int) -> None:
            if not branch_ids:
                return
            total_side = max(1, sum(leaf_weight(b) for b in branch_ids))
            y_cur = 55.0
            usable_h = float(canvas_h - 110)

            def recurse(nid: str, depth: int, y0: float, y1: float) -> None:
                by_id[nid]["x"] = round(cx + sign * (230 + (depth - 1) * 215))
                by_id[nid]["y"] = round((y0 + y1) / 2.0)
                ch = children.get(nid, [])
                if not ch:
                    return
                w_s = max(1, sum(leaf_weight(c) for c in ch))
                c_y = y0
                for c in ch:
                    sp = (y1 - y0) * (leaf_weight(c) / w_s)
                    recurse(c, depth + 1, c_y, c_y + sp)
                    c_y += sp

            for b in branch_ids:
                sp = usable_h * (leaf_weight(b) / total_side)
                recurse(b, 1, y_cur, y_cur + sp)
                y_cur += sp

        place_side(right_l1, 1)
        place_side(left_l1, -1)

    out = []
    for n in nodes:
        item = by_id[n["id"]]
        pg = item.get("pdf_page_index") or item.get("page")
        if pg:
            item["page"] = pg
            item["pdf_page_index"] = pg
        out.append(item)
    return out


def build_mind_map_draft(
    db: Session,
    book_id: str,
    chapter_number: int = 1,
    max_depth: int = 2,
    with_terms: bool = True,
    with_simulations: bool = True,
    topic_keyword: str | None = None,
    layout: str = "mindmap",
) -> dict[str, Any]:
    """Create a rich, auto-laid-out mind map from textbook headings, glossary terms, or a custom topic."""
    version = db.query(BookVersion).filter(BookVersion.book_id == book_id, BookVersion.is_current.is_(True)).first()
    if not version:
        return {"title": "", "nodes": [], "edges": []}

    # Topic-focused mind map across book/chapter when keyword is provided
    if topic_keyword and topic_keyword.strip():
        kw = topic_keyword.strip()
        kw_norm = normalize_vi(kw)
        hit_data = search_book_content(db, kw, book_id=book_id, has_user=True, limit=6)
        root_page = hit_data["results"][0]["pdf_page_index"] if hit_data["results"] else 1
        nodes: list[dict[str, Any]] = [{
            "id": "root",
            "label": kw[:56],
            "page": root_page,
            "pdf_page_index": root_page,
            "level": 0,
            "parent": None,
            "group": "core",
            "note": f"Sơ đồ tư duy chuyên đề “{kw}” trích xuất từ giáo trình.",
        }]
        edges: list[dict[str, Any]] = []

        # Branch 1: Related Sections
        all_secs = (
            db.query(Section, Chapter)
            .join(Chapter, Section.chapter_id == Chapter.id)
            .filter(Chapter.book_version_id == version.id)
            .order_by(Chapter.chapter_number, Section.sort_order)
            .all()
        )
        matched_secs = [
            (s, c) for s, c in all_secs
            if kw_norm in normalize_vi(f"{s.code} {s.title}")
            or any(t in normalize_vi(s.title) for t in kw_norm.split() if len(t) >= 3)
        ][:6]
        if matched_secs:
            nodes.append({"id": "b_sec", "label": "Các mục trong giáo trình", "page": matched_secs[0][0].pdf_page_index, "level": 1, "parent": "root", "group": "d1"})
            edges.append({"from": "root", "to": "b_sec", "label": "cấu trúc"})
            for s, c in matched_secs:
                sid = f"sec_{s.id[:8]}"
                nodes.append({
                    "id": sid,
                    "label": f"C{c.chapter_number} • {s.code} {s.title}"[:54],
                    "page": s.pdf_page_index,
                    "level": 2,
                    "parent": "b_sec",
                    "group": "d2",
                })
                edges.append({"from": "b_sec", "to": sid, "label": f"tr.{s.pdf_page_index}"})

        # Branch 2: Glossary concepts
        if hit_data["glossary"]:
            nodes.append({"id": "b_term", "label": "Khái niệm & Thuật ngữ", "page": root_page, "level": 1, "parent": "root", "group": "term"})
            edges.append({"from": "root", "to": "b_term", "label": "định nghĩa"})
            for g in hit_data["glossary"][:5]:
                gid = f"gt_{g['id'][:8]}"
                nodes.append({
                    "id": gid,
                    "label": g["term_vi"][:46],
                    "page": g.get("pdf_page_index") or root_page,
                    "level": 2,
                    "parent": "b_term",
                    "group": "term",
                    "note": g["definition_vi"][:220],
                })
                edges.append({"from": "b_term", "to": gid, "label": ""})

        # Branch 3: Key verbatim passages from book pages
        if hit_data["results"]:
            nodes.append({"id": "b_pts", "label": "Luận điểm & Lưu ý kỹ thuật", "page": root_page, "level": 1, "parent": "root", "group": "d1"})
            edges.append({"from": "root", "to": "b_pts", "label": "nội dung"})
            for idx, h in enumerate(hit_data["results"][:4], 1):
                pid = f"pt_{idx}"
                short_snip = re.sub(r"\s+", " ", h["snippet"]).strip()[:52] + "…"
                nodes.append({
                    "id": pid,
                    "label": f"Tr.{h['pdf_page_index']}: {short_snip}",
                    "page": h["pdf_page_index"],
                    "level": 2,
                    "parent": "b_pts",
                    "group": "d3",
                    "note": h["snippet"][:240],
                })
                edges.append({"from": "b_pts", "to": pid, "label": ""})

        laid_out = layout_mind_map_nodes(nodes, edges, layout=layout)
        return {"title": f"Sơ đồ chuyên đề: {kw}"[:120], "chapter_number": chapter_number, "nodes": laid_out, "edges": edges}

    ch = db.query(Chapter).filter(Chapter.book_version_id == version.id, Chapter.chapter_number == chapter_number).first()
    if not ch:
        ch = db.query(Chapter).filter(Chapter.book_version_id == version.id).order_by(Chapter.chapter_number).first()
    if not ch:
        return {"title": "", "nodes": [], "edges": []}

    secs = db.query(Section).filter(Section.chapter_id == ch.id).order_by(Section.sort_order).all()
    prefix_num = str(ch.chapter_number)
    clean_ch_title = re.sub(r"^Chương\s*\d+\s*[:.\-–]?\s*", "", ch.title, flags=re.I).strip() or ch.title
    nodes = [{
        "id": "root",
        "label": f"Chương {ch.chapter_number}: {clean_ch_title}"[:58],
        "page": ch.pdf_page_start,
        "pdf_page_index": ch.pdf_page_start,
        "level": 0,
        "parent": None,
        "group": "core",
        "note": f"Trang PDF {ch.pdf_page_start}–{ch.pdf_page_end}",
    }]
    edges = []
    code_to_id: dict[str, str] = {}
    child_count: dict[str, int] = {}

    for s in secs:
        code = (s.code or "").strip(".")
        parts = [p for p in code.split(".") if p]
        if not parts or parts[0] != prefix_num:
            continue
        depth = len(parts) - 1
        if depth < 1 or depth > max_depth:
            continue
        nid = "s_" + code.replace(".", "_")
        if nid in code_to_id.values():
            continue
        parent_code = ".".join(parts[:-1])
        parent_id = code_to_id.get(parent_code, "root")
        # Keep diagram clean and readable (cap children per branch at 8)
        if depth >= 2 and child_count.get(parent_id, 0) >= 7:
            continue
        child_count[parent_id] = child_count.get(parent_id, 0) + 1
        nodes.append({
            "id": nid,
            "label": f"{code} {s.title}"[:56],
            "page": s.pdf_page_index,
            "pdf_page_index": s.pdf_page_index,
            "level": depth,
            "parent": parent_id,
            "group": f"d{min(depth, 3)}",
        })
        edges.append({"from": parent_id, "to": nid, "label": ""})
        code_to_id[code] = nid

    if with_terms:
        sec_nodes = [n for n in nodes if n["id"] != "root" and n.get("page")]
        added_terms = 0
        for g in db.query(GlossaryTerm).filter(GlossaryTerm.book_id == book_id).all():
            if added_terms >= 8:
                break
            if not g.pdf_page_index or not (ch.pdf_page_start <= g.pdf_page_index <= ch.pdf_page_end):
                continue
            cands = [n for n in sec_nodes if n["page"] <= g.pdf_page_index]
            parent_id = max(cands, key=lambda n: (n["page"], n["level"]))["id"] if cands else "root"
            tid = f"t_{g.id[:8]}"
            nodes.append({
                "id": tid,
                "label": f"★ {g.term_vi}"[:46],
                "page": g.pdf_page_index,
                "pdf_page_index": g.pdf_page_index,
                "level": 2,
                "parent": parent_id,
                "group": "term",
                "note": (g.definition_vi or "")[:220],
            })
            edges.append({"from": parent_id, "to": tid, "label": "thuật ngữ"})
            added_terms += 1

    if with_simulations:
        sims = db.query(Simulation).filter(Simulation.book_id == book_id, Simulation.chapter_number == ch.chapter_number).all()
        if sims:
            nodes.append({
                "id": "b_sim",
                "label": "Mô hình 3D & Thực hành",
                "page": ch.pdf_page_start,
                "pdf_page_index": ch.pdf_page_start,
                "level": 1,
                "parent": "root",
                "group": "sim",
            })
            edges.append({"from": "root", "to": "b_sim", "label": "3D Lab"})
            for sm in sims[:4]:
                sm_id = f"sim_{sm.id[:8]}"
                nodes.append({
                    "id": sm_id,
                    "label": f"3D: {sm.title}"[:52],
                    "page": ch.pdf_page_start,
                    "pdf_page_index": ch.pdf_page_start,
                    "level": 2,
                    "parent": "b_sim",
                    "group": "sim",
                    "sim_slug": sm.slug,
                    "note": (sm.description or sm.level_badge)[:200],
                })
                edges.append({"from": "b_sim", "to": sm_id, "label": ""})

    laid_out = layout_mind_map_nodes(nodes, edges, layout=layout)
    return {
        "title": f"Sơ đồ tư duy Chương {ch.chapter_number}: {clean_ch_title}"[:120],
        "chapter_number": ch.chapter_number,
        "nodes": laid_out,
        "edges": edges,
    }


def generate_oral_exam_prompt(
    db: Session,
    book_id: str,
    chapter_number: int | None = None,
    seed: int | None = None,
) -> dict[str, Any]:
    """Create an interactive Viva/Oral exam prompt grounded in textbook concepts (separate from the 44 review questions)."""
    rng = random.Random(seed if seed is not None else random.randrange(1, 10**9))
    version = db.query(BookVersion).filter(BookVersion.book_id == book_id, BookVersion.is_current.is_(True)).first()
    if not version:
        return {"error": "Giáo trình chưa có phiên bản hiện hành."}

    chapters = db.query(Chapter).filter(Chapter.book_version_id == version.id).order_by(Chapter.chapter_number).all()
    ch = next((c for c in chapters if c.chapter_number == chapter_number), None) if chapter_number else rng.choice(chapters)
    if not ch and chapters:
        ch = chapters[0]

    terms = [
        g for g in db.query(GlossaryTerm).filter(GlossaryTerm.book_id == book_id).all()
        if g.pdf_page_index and ch and (ch.pdf_page_start <= g.pdf_page_index <= ch.pdf_page_end)
    ]
    secs = db.query(Section).filter(Section.chapter_id == ch.id, Section.level <= 2).all() if ch else []

    if terms:
        target_term = rng.choice(terms)
        topic_title = target_term.term_vi
        source_page = target_term.pdf_page_index or (ch.pdf_page_start if ch else 1)
        def_words = [
            w for w in re.findall(r"[a-zA-ZÀ-ỹ]{4,}", target_term.definition_vi or "")
            if normalize_vi(w) not in {"trong", "nhung", "duoc", "cong", "trinh", "theo", "bang", "hoac"}
        ]
        key_terms = list(dict.fromkeys([target_term.term_vi] + def_words[:6]))[:6]
        oral_q = (
            f"[Vấn đáp Ôn thi Chương {ch.chapter_number}] Hãy trình bày bằng lời của bạn bản chất kỹ thuật của "
            f"**{target_term.term_vi}**: (1) Khái niệm & nguyên lý làm việc; (2) Điều kiện địa chất / phạm vi áp dụng phù hợp; "
            f"(3) Một lưu ý kiểm soát chất lượng hoặc rủi ro sự cố ngoài hiện trường."
        )
    elif secs:
        sec = rng.choice(secs)
        topic_title = f"{sec.code} {sec.title}"
        source_page = sec.pdf_page_index or (ch.pdf_page_start if ch else 1)
        key_terms = [w for w in sec.title.split() if len(w) >= 3][:5]
        oral_q = (
            f"[Vấn đáp Ôn thi Chương {ch.chapter_number}] Dựa trên mục **{sec.code} – {sec.title}**, "
            "hãy phân tích nguyên lý chủ đạo, trình tự thực hiện và các chỉ tiêu cần kiểm tra nghiệm thu."
        )
    else:
        topic_title = ch.title if ch else "Tổng quan giáo trình"
        source_page = ch.pdf_page_start if ch else 1
        key_terms = ["địa chất", "nguyên lý", "thi công", "kiểm tra"]
        oral_q = f"Hãy tóm tắt các luận điểm kỹ thuật quan trọng nhất trong {topic_title}."

    return {
        "topic_title": topic_title,
        "chapter_number": ch.chapter_number if ch else 1,
        "source_page": source_page,
        "oral_question": oral_q,
        "expected_dimensions": [
            "Khái niệm & bản chất / nguyên lý cơ học",
            "Điều kiện địa chất và phạm vi áp dụng",
            "Trình tự thi công hoặc thiết bị chủ đạo",
            "Kiểm soát chất lượng, nghiệm thu & phòng ngừa sự cố",
        ],
        "key_terms": key_terms,
        "label": "Câu hỏi vấn đáp tự luyện do Trợ lý AI tạo từ thuật ngữ/mục lục giáo trình",
    }


def evaluate_oral_exam_answer(
    db: Session,
    book_id: str,
    topic_title: str,
    chapter_number: int,
    source_page: int,
    key_terms: list[str],
    student_answer: str,
) -> dict[str, Any]:
    """Score & coach a student's oral-exam practice response without writing a full essay for them."""
    ans_clean = _clean(student_answer)
    ans_norm = normalize_vi(ans_clean)
    word_count = len(ans_clean.split())

    rubric_groups = [
        ("Bản chất & nguyên lý làm việc", ["nguyen ly", "ban chat", "co che", "tac dung", "la ", "giup", "giam", "tang", "chiu tai", "thoat nuoc", "chong tham"]),
        ("Điều kiện địa chất & phạm vi áp dụng", ["dia chat", "dat yeu", "bun", "set", "cat", "muc nuoc", "ap dung", "dieu kien", "chieu sau", "tai trong"]),
        ("Thiết bị & trình tự thi công", ["trinh tu", "buoc", "thiet bi", "may", "khoan", "ep", "dong", "phut", "ong", "be tong", "long thep"]),
        ("Kiểm tra chất lượng & an toàn sự cố", ["kiem tra", "nghiem thu", "su co", "an toan", "chat luong", "sai so", "quan trac", "do sut", "ap luc"]),
    ]

    matched_dims: list[str] = []
    missing_dims: list[str] = []
    for label, kws in rubric_groups:
        if any(k in ans_norm for k in kws):
            matched_dims.append(label)
        else:
            missing_dims.append(label)

    hit_terms = [t for t in key_terms if normalize_vi(t) in ans_norm]
    missed_terms = [t for t in key_terms if normalize_vi(t) not in ans_norm]

    # Reference self-practice score out of 10
    len_pts = min(3.0, (word_count / 45.0) * 3.0)
    dim_pts = (len(matched_dims) / len(rubric_groups)) * 4.5
    term_pts = (len(hit_terms) / max(1, len(key_terms))) * 2.5
    score_10 = round(min(10.0, len_pts + dim_pts + term_pts), 1)

    if score_10 >= 8.0:
        verdict = "Nắm vững bản chất — Sẵn sàng bảo vệ vấn đáp"
    elif score_10 >= 5.5:
        verdict = "Đạt ý chính — Cần bổ sung chiều sâu kỹ thuật & nghiệm thu"
    else:
        verdict = "Cần ôn lại kiến thức nền tảng trong giáo trình"

    follow_up = (
        f"Câu hỏi xoáy sâu thêm về **{topic_title}**: Nếu ra công trường gặp điều kiện mực nước ngầm biến đổi bất thường "
        "hoặc sai số vượt ngưỡng cho phép, bạn sẽ kiểm tra thông số nào đầu tiên trước khi quyết định xử lý?"
        if not missing_dims
        else f"Câu hỏi gợi mở bổ sung: Trong phần trả lời vừa rồi bạn chưa phân tích rõ khía cạnh **{missing_dims[0]}** đối với *{topic_title}*. Hãy đọc trang PDF {source_page} và bổ sung ý này!"
    )

    return {
        "score_10": score_10,
        "score_disclaimer": "Điểm tự luyện tham khảo theo tiêu chí từ khóa & cấu trúc lập luận (không phải điểm thi chính thức).",
        "verdict_label": verdict,
        "word_count": word_count,
        "matched_dimensions": matched_dims,
        "missing_dimensions": missing_dims,
        "hit_terms": hit_terms,
        "suggested_terms_to_review": missed_terms[:5],
        "follow_up_question": follow_up,
        "review_citations": [
            {
                "pdf_page_index": source_page,
                "label": f"Đọc lại Chương {chapter_number} – {topic_title} (Trang PDF {source_page})",
            }
        ],
    }
