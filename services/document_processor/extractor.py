"""Universal Document Processing Engine for TLU SmartBook Studio.

Ingests immutable DOCX/PDF source documents, preserves original text verbatim,
maps structural elements (chapters, sections, figures, tables, equations, review
questions, case studies) to normalized PDF page coordinates, extracts embedded
media, classifies pedagogical content, and records source anomalies for author review
without ever altering original content.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pymupdf
from docx import Document


MATH_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
OFFICE_NS = "{urn:schemas-microsoft-com:office:office}"
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
BLIP_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
VML_NS = "{urn:schemas-microsoft-com:vml}"


CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "definition": ["khái niệm", "định nghĩa", "là gì", "được hiểu là", "gọi là"],
    "principle": ["nguyên lý", "cơ chế", "bản chất", "hoạt động dựa trên"],
    "structure": ["cấu tạo", "thành phần", "bộ phận", "kết cấu gồm"],
    "process": ["trình tự", "quy trình", "bước 1", "bước 2", "các bước", "giai đoạn"],
    "equipment": ["thiết bị", "máy khoan", "máy ép", "búa", "cần trục", "cảm biến"],
    "material": ["vật liệu", "xi măng", "bentonite", "bấc thấm", "cát", "đá dăm", "cốt thép", "vải địa"],
    "formula": ["công thức", "xác định theo", "trong đó:"],
    "calculation": ["tính toán", "ví dụ áp dụng", "thay số", "hệ số an toàn"],
    "applicability": ["điều kiện áp dụng", "phạm vi áp dụng", "thích hợp", "phù hợp"],
    "pros_cons": ["ưu điểm", "nhược điểm", "hạn chế", "lợi ích"],
    "risk": ["nguy cơ", "rủi ro", "mất ổn định", "xói ngầm", "trồi đáy", "lún lệch"],
    "incident": ["sự cố", "khắc phục", "xử lý sự cố", "chối giả", "sập thành", "trào vữa", "tắc ống"],
    "inspection": ["kiểm tra", "thí nghiệm", "quan trắc", "siêu âm", "nén tĩnh", "ép nước", "pda", "pit"],
    "acceptance": ["nghiệm thu", "sai số cho phép", "hồ sơ hoàn công", "đạt yêu cầu"],
    "example": ["ví dụ", "thực tiễn", "cầu cần thơ", "hòa bình", "metro", "long hậu"],
    "question": ["câu hỏi", "bài tập", "tình huống"],
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def strip_accents(text: str) -> str:
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def classify_text(text: str) -> list[str]:
    low = text.lower()
    matched = [cat for cat, kws in CATEGORY_KEYWORDS.items() if any(kw in low for kw in kws)]
    return matched or ["general"]


def propose_resource_types(categories: list[str], text: str, domain: str = "foundation_engineering") -> tuple[list[str], str]:
    """Recommend appropriate learning resource formats with explicit pedagogical rationale."""
    proposals: list[str] = ["explanation"]
    reasons: list[str] = []
    if domain == "foundation_engineering":
        if "process" in categories or "equipment" in categories:
            proposals.extend(["sequence", "model_3d", "video_3d"])
            reasons.append("Nội dung trình tự/thiết bị thi công cần trực quan hóa từng bước qua mô hình 3D và animation.")
        if "structure" in categories:
            proposals.extend(["diagram", "model_3d"])
            reasons.append("Cấu tạo kỹ thuật cần mặt cắt tách lớp để quan sát chi tiết bên trong.")
        if "formula" in categories or "calculation" in categories:
            proposals.extend(["formula_tool", "virtual_lab"])
            reasons.append("Công thức tính toán cần giải thích biến số, đơn vị và công cụ kiểm chứng số liệu.")
        if "incident" in categories or "risk" in categories:
            proposals.extend(["incident_case", "video_3d"])
            reasons.append("Tình huống sự cố cần phân tích hiện tượng, nguyên nhân, chỉ tiêu kiểm tra và hướng xử lý.")
        if "pros_cons" in categories or "applicability" in categories:
            proposals.append("comparison")
            reasons.append("Nội dung so sánh/điều kiện áp dụng phù hợp bảng so sánh và sơ đồ lựa chọn giải pháp.")
        if "inspection" in categories or "acceptance" in categories:
            proposals.append("checklist_qc")
            reasons.append("Nội dung kiểm tra, nghiệm thu cần checklist thông số dung sai và phương pháp thử.")
    else:
        if "process" in categories:
            proposals.append("diagram")
            reasons.append("Quy trình pháp lý/quản lý phù hợp sơ đồ quy trình và cây quyết định thay vì mô hình 3D không cần thiết.")
        if "risk" in categories or "question" in categories:
            proposals.append("case_study")
            reasons.append("Nội dung tình huống quản lý/pháp luật phù hợp bài tập phân tích tình huống.")
        if "formula" in categories or "calculation" in categories:
            proposals.append("formula_tool")
            reasons.append("Chỉ tiêu định lượng phù hợp bảng tính kiểm chứng.")
    if not reasons:
        reasons.append("Nội dung khái niệm/lý thuyết nền tảng phù hợp giải thích trực quan và thuật ngữ liên kết.")
    # Deduplicate preserving order
    deduped = list(dict.fromkeys(proposals))
    return deduped, " ".join(reasons)


def extract_docx_media(docx_path: Path, out_dir: Path, chapter_num: int) -> dict[str, dict[str, Any]]:
    """Extract embedded images from a DOCX archive into storage without altering the source DOCX."""
    out_dir.mkdir(parents=True, exist_ok=True)
    rels_map: dict[str, str] = {}
    extracted: dict[str, dict[str, Any]] = {}
    with zipfile.ZipFile(docx_path, "r") as z:
        if "word/_rels/document.xml.rels" in z.namelist():
            rels_root = ET.fromstring(z.read("word/_rels/document.xml.rels"))
            for rel in rels_root:
                rid = rel.attrib.get("Id")
                target = rel.attrib.get("Target", "")
                if rid and "media/" in target:
                    rels_map[rid] = "word/" + target.lstrip("/")
        for rid, media_internal in rels_map.items():
            if media_internal in z.namelist():
                raw = z.read(media_internal)
                ext = Path(media_internal).suffix.lower() or ".bin"
                safe_name = f"ch{chapter_num}_{rid}_{Path(media_internal).name}"
                dest = out_dir / safe_name
                dest.write_bytes(raw)
                extracted[rid] = {
                    "rid": rid,
                    "original_internal_path": media_internal,
                    "saved_name": safe_name,
                    "ext": ext,
                    "size_bytes": len(raw),
                    "sha256": hashlib.sha256(raw).hexdigest(),
                }
    return extracted


def find_text_bbox_on_pdf(pdf_doc: pymupdf.Document, query: str, page_hint_start: int = 0) -> tuple[int, list[float]] | None:
    """Locate normalized [x, y, w, h] coordinates in [0, 1] for a snippet on PDF pages."""
    clean = re.sub(r"\s+", " ", query).strip()
    if len(clean) < 6:
        return None
    snippets = [clean[:64], clean[:36], clean[:20]]
    total_pages = len(pdf_doc)
    search_order = list(range(max(0, page_hint_start), total_pages)) + list(range(0, max(0, page_hint_start)))
    for sn in snippets:
        if len(sn) < 5:
            continue
        for p_idx in search_order:
            page = pdf_doc[p_idx]
            rects = page.search_for(sn)
            if rects:
                r = rects[0]
                pw, ph = page.rect.width, page.rect.height
                return (
                    p_idx + 1,
                    [
                        round(max(0.0, r.x0 / pw), 4),
                        round(max(0.0, r.y0 / ph), 4),
                        round(min(1.0, max(0.04, (r.x1 - r.x0) / pw)), 4),
                        round(min(1.0, max(0.025, (r.y1 - r.y0) / ph)), 4),
                    ],
                )
    return None


@dataclass
class ChapterAnalysisResult:
    chapter_number: int
    source_file: str
    source_sha256: str
    title: str
    sections: list[dict[str, Any]] = field(default_factory=list)
    paragraphs: list[dict[str, Any]] = field(default_factory=list)
    figures: list[dict[str, Any]] = field(default_factory=list)
    tables: list[dict[str, Any]] = field(default_factory=list)
    equations: list[dict[str, Any]] = field(default_factory=list)
    review_questions: list[dict[str, Any]] = field(default_factory=list)
    case_studies: list[dict[str, Any]] = field(default_factory=list)
    anomalies: list[dict[str, Any]] = field(default_factory=list)
    media_files: list[dict[str, Any]] = field(default_factory=list)


def analyze_chapter_docx(
    docx_path: Path,
    pdf_path: Path | None,
    chapter_number: int,
    media_out_dir: Path,
    global_page_offset: int = 0,
    domain: str = "foundation_engineering",
) -> ChapterAnalysisResult:
    doc = Document(str(docx_path))
    pdf_doc = pymupdf.open(str(pdf_path)) if (pdf_path and pdf_path.exists()) else None
    extracted_media = extract_docx_media(docx_path, media_out_dir, chapter_number)

    res = ChapterAnalysisResult(
        chapter_number=chapter_number,
        source_file=docx_path.name,
        source_sha256=sha256_file(docx_path),
        title=f"Chương {chapter_number}",
        media_files=list(extracted_media.values()),
    )

    last_page_hint = 0
    current_section_code = f"{chapter_number}"
    current_section_title = res.title
    in_review_questions = False
    in_case_study = False
    case_study_lines: list[str] = []
    seen_section_codes: dict[str, int] = {}
    seen_figure_nums: dict[str, int] = {}
    pending_rids: list[str] = []

    def locate(text: str) -> tuple[int | None, list[float] | None]:
        nonlocal last_page_hint
        if pdf_doc is None:
            return None, None
        found = find_text_bbox_on_pdf(pdf_doc, text, last_page_hint)
        if found:
            local_pg, bbox = found
            last_page_hint = local_pg - 1
            return global_page_offset + local_pg, bbox
        return None, None

    # Parse chapter title from first Tenchuong or first heading
    title_parts: list[str] = []
    for p in doc.paragraphs[:6]:
        st = p.style.name if p.style else ""
        txt = p.text.strip()
        if st == "Tenchuong" and txt:
            title_parts.append(txt)
    if title_parts:
        joined = " - ".join(title_parts)
        # Keep exact line formatting normalized cleanly for index
        res.title = re.sub(r"\s+", " ", joined).strip()

    for idx, p in enumerate(doc.paragraphs):
        raw_text = p.text
        txt = raw_text.strip()
        st = p.style.name if p.style else "Normal"
        xml_str = p._element.xml

        # Detect embedded rIds in paragraph XML
        rids_in_p = re.findall(r'r:(?:embed|id)="(rId\d+)"', xml_str)
        for rid in rids_in_p:
            if rid in extracted_media and rid not in pending_rids:
                pending_rids.append(rid)

        has_omath = "oMath" in xml_str
        has_ole = "OLEObject" in xml_str

        if not txt and not has_omath and not has_ole and not rids_in_p:
            continue

        # Anomaly checks (NEVER edit source text — record for author review!)
        if "Error! No text of specified style in document" in txt:
            res.anomalies.append({
                "chapter": chapter_number,
                "paragraph_index": idx,
                "type": "broken_word_field",
                "snippet": txt[:140],
                "recommendation": "Rà soát tham chiếu chéo Word bị lỗi Error! No text of specified style in document.",
            })
        if re.search(r"\b(?:trong|ở|tại|xem|như|mục|bảng|hình)\s+0(?:\s|[.,;)]|$)", txt, re.I):
            res.anomalies.append({
                "chapter": chapter_number,
                "paragraph_index": idx,
                "type": "broken_cross_reference_zero",
                "snippet": txt[:140],
                "recommendation": "Kiểm tra tham chiếu chéo hiển thị số '0' trong bản Word gốc.",
            })

        # Review questions boundary detection
        if re.search(r"^CÂU HỎI ÔN TẬP", txt, re.I):
            in_review_questions = True
            in_case_study = False
            gpage, bbox = locate(txt)
            res.sections.append({
                "code": f"{chapter_number}.QA",
                "title": txt,
                "level": 2,
                "paragraph_index": idx,
                "global_pdf_page": gpage,
                "bbox": bbox,
            })
            continue

        if re.search(r"^TÀI LIỆU THAM KHẢO", txt, re.I):
            in_review_questions = False
            in_case_study = False
            continue

        if in_review_questions:
            if re.match(r"^Bài tập tình huống", txt, re.I):
                in_case_study = True
                case_study_lines.append(txt)
                continue
            if in_case_study:
                case_study_lines.append(txt)
                continue
            if st == "List Paragraph" or (txt and not txt.startswith("GIÁO TRÌNH") and idx < len(doc.paragraphs) - 10):
                # Stop before end colophon in C6
                if re.match(r"^(GIÁO TRÌNH$|Chịu trách nhiệm xuất bản|Giám đốc - Tổng biên tập|Biên tập:|Chế bản điện tử:|Sửa bản in:|Trình bày bìa:|Đối tác liên kết:|Xuất bản phẩm đăng tại)", txt):
                    in_review_questions = False
                else:
                    gpage, bbox = locate(txt)
                    res.review_questions.append({
                        "chapter": chapter_number,
                        "order_in_chapter": len(res.review_questions) + 1,
                        "question_text": raw_text.strip(),
                        "paragraph_index": idx,
                        "global_pdf_page": gpage,
                        "bbox": bbox,
                    })
                    continue

        # Section detection
        sec_match = re.match(r"^(\d+(?:\.\d+){1,3})\.?\s+(.+)$", txt)
        if sec_match and any(k in st.lower() for k in ["heading", "1.1.1.1", "noidung"]):
            code = sec_match.group(1)
            sec_title = sec_match.group(2).strip()
            level = code.count(".") + 1
            if code in seen_section_codes:
                res.anomalies.append({
                    "chapter": chapter_number,
                    "paragraph_index": idx,
                    "type": "duplicate_or_misnumbered_heading",
                    "snippet": txt[:140],
                    "recommendation": f"Số mục '{code}' xuất hiện trùng hoặc sai thứ tự chương/mục — đề nghị tác giả rà soát.",
                })
            seen_section_codes[code] = idx
            current_section_code = code
            current_section_title = sec_title
            gpage, bbox = locate(txt)
            res.sections.append({
                "code": code,
                "title": sec_title,
                "full_heading": txt,
                "level": level,
                "style": st,
                "paragraph_index": idx,
                "global_pdf_page": gpage,
                "bbox": bbox,
            })

        # Figure caption detection
        fig_match = re.match(r"^(Hình\s+\d+(?:[.\-]\d+)*)\s*[.:]?\s*(.*)$", txt)
        if fig_match:
            fig_code = fig_match.group(1)
            if fig_code in seen_figure_nums:
                res.anomalies.append({
                    "chapter": chapter_number,
                    "paragraph_index": idx,
                    "type": "duplicate_figure_number",
                    "snippet": txt[:140],
                    "recommendation": f"Số hiệu '{fig_code}' bị lặp lại trong chương {chapter_number}.",
                })
            seen_figure_nums[fig_code] = idx
            gpage, bbox = locate(txt)
            linked_media = [extracted_media[r]["saved_name"] for r in pending_rids if r in extracted_media]
            pending_rids.clear()
            res.figures.append({
                "chapter": chapter_number,
                "section_code": current_section_code,
                "figure_code": fig_code,
                "caption": txt,
                "paragraph_index": idx,
                "media_files": linked_media,
                "global_pdf_page": gpage,
                "bbox": bbox,
            })

        # Table caption detection
        tbl_match = re.match(r"^(Bảng\s+\d+(?:[.\-]\d+)*)\s*[.:]?\s*(.*)$", txt)
        if tbl_match:
            gpage, bbox = locate(txt)
            res.tables.append({
                "chapter": chapter_number,
                "section_code": current_section_code,
                "table_code": tbl_match.group(1),
                "caption": txt,
                "paragraph_index": idx,
                "global_pdf_page": gpage,
                "bbox": bbox,
            })

        # Equations inside paragraph XML
        if has_omath or has_ole:
            gpage, bbox = locate(txt) if txt else (None, None)
            res.equations.append({
                "chapter": chapter_number,
                "section_code": current_section_code,
                "kind": "oMath" if has_omath else "OLEObject",
                "context_text": txt[:200],
                "paragraph_index": idx,
                "global_pdf_page": gpage,
                "bbox": bbox,
            })

        # Paragraph block with classification
        if txt and len(txt) >= 15:
            cats = classify_text(txt)
            props, rationale = propose_resource_types(cats, txt, domain=domain)
            res.paragraphs.append({
                "chapter": chapter_number,
                "section_code": current_section_code,
                "section_title": current_section_title,
                "paragraph_index": idx,
                "style": st,
                "text": raw_text.strip(),
                "categories": cats,
                "proposed_resources": props,
                "proposal_rationale": rationale,
            })

    if case_study_lines:
        gpage, bbox = locate(case_study_lines[0])
        res.case_studies.append({
            "chapter": chapter_number,
            "title": "Bài tập tình huống Chương 5 – Bảo vệ hố móng tầng hầm tòa nhà 12 tầng",
            "raw_text": "\n".join(case_study_lines),
            "global_pdf_page": gpage,
            "bbox": bbox,
        })

    # Inspect Word tables for numbered equations `(x.y)` and structured data tables
    for t_idx, tbl in enumerate(doc.tables):
        row_count = len(tbl.rows)
        col_count = len(tbl.columns)
        preview = []
        all_cells_text = []
        for r in tbl.rows[:12]:
            row_cells = [c.text.strip().replace("\n", " ") for c in r.cells]
            preview.append(row_cells)
            all_cells_text.extend(row_cells)
        joined_tbl = " ".join(all_cells_text)
        eq_num_match = re.findall(r"\((\d+\.\d+)\)", joined_tbl)
        is_eq_table = row_count <= 2 and col_count <= 3 and bool(eq_num_match)
        if is_eq_table:
            eq_label = f"({eq_num_match[-1]})"
            gpage, bbox = locate(eq_label)
            res.equations.append({
                "chapter": chapter_number,
                "section_code": current_section_code,
                "kind": "numbered_equation_table",
                "equation_number": eq_label,
                "context_text": joined_tbl[:240],
                "table_index": t_idx,
                "global_pdf_page": gpage,
                "bbox": bbox,
            })
        elif row_count >= 2:
            # Structured data table
            gpage, bbox = locate(preview[0][0]) if preview and preview[0] else (None, None)
            res.tables.append({
                "chapter": chapter_number,
                "section_code": current_section_code,
                "table_code": f"DOCX-T{t_idx:02d}",
                "caption": f"Bảng dữ liệu ({row_count}x{col_count}): " + " | ".join(preview[0][:4]),
                "rows": row_count,
                "cols": col_count,
                "preview_rows": preview[:6],
                "table_index": t_idx,
                "global_pdf_page": gpage,
                "bbox": bbox,
            })

        if "Error! No text of specified style in document" in joined_tbl:
            res.anomalies.append({
                "chapter": chapter_number,
                "table_index": t_idx,
                "type": "broken_word_field_in_table",
                "snippet": joined_tbl[:140],
                "recommendation": "Rà soát công thức/số hiệu trong bảng có lỗi Error! No text of specified style in document.",
            })

    if pdf_doc is not None:
        pdf_doc.close()
    return res
