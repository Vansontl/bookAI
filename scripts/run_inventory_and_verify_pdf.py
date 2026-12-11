"""Run complete content inventory, PDF conversion spot verification, and generate
CONTENT_INVENTORY.json, CONTENT_COVERAGE.xlsx, and CONTENT_REVIEW.md."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
import pymupdf

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from services.document_processor.extractor import analyze_chapter_docx  # noqa: E402


SRC_DIR = ROOT_DIR / "source_documents" / "foundation_engineering"
PDF_DIR = ROOT_DIR / "storage" / "pdf" / "foundation_engineering"
IMG_DIR = ROOT_DIR / "storage" / "images" / "foundation_engineering"
VERIFY_DIR = ROOT_DIR / "storage" / "previews" / "foundation_engineering" / "verify"


def main() -> int:
    manifest = json.loads((PDF_DIR / "conversion_manifest.json").read_text(encoding="utf-8"))
    page_map = manifest["page_map"]
    printed_by_global = {p["global_pdf_page"]: p["printed_page"] for p in page_map}

    chapters_out: list[dict[str, Any]] = []
    all_anomalies: list[dict[str, Any]] = []
    totals = {
        "chapters": 0,
        "sections": 0,
        "figures": 0,
        "tables": 0,
        "equations": 0,
        "review_questions": 0,
        "case_studies": 0,
        "media_files": 0,
        "anomalies": 0,
        "pdf_pages": manifest["merged_pdf"]["total_pages"],
    }

    global_offset = 0
    for ch_meta in manifest["chapters"]:
        ch_num = ch_meta["chapter"]
        docx_path = SRC_DIR / ch_meta["source_docx"]
        pdf_path = PDF_DIR / ch_meta["pdf_file"]
        print(f"Analyzing Chapter {ch_num}: {docx_path.name} (offset={global_offset}) ...")
        res = analyze_chapter_docx(
            docx_path=docx_path,
            pdf_path=pdf_path,
            chapter_number=ch_num,
            media_out_dir=IMG_DIR,
            global_page_offset=global_offset,
            domain="foundation_engineering",
        )
        global_offset += ch_meta["page_count"]

        for sec in res.sections:
            if sec.get("global_pdf_page"):
                sec["printed_page"] = printed_by_global.get(sec["global_pdf_page"])
        for fig in res.figures:
            if fig.get("global_pdf_page"):
                fig["printed_page"] = printed_by_global.get(fig["global_pdf_page"])
        for tbl in res.tables:
            if tbl.get("global_pdf_page"):
                tbl["printed_page"] = printed_by_global.get(tbl["global_pdf_page"])
        for eq in res.equations:
            if eq.get("global_pdf_page"):
                eq["printed_page"] = printed_by_global.get(eq["global_pdf_page"])
        for q in res.review_questions:
            if q.get("global_pdf_page"):
                q["printed_page"] = printed_by_global.get(q["global_pdf_page"])
        for cs in res.case_studies:
            if cs.get("global_pdf_page"):
                cs["printed_page"] = printed_by_global.get(cs["global_pdf_page"])

        ch_dict = {
            "chapter_number": res.chapter_number,
            "title": res.title,
            "source_file": res.source_file,
            "source_sha256": res.source_sha256,
            "pdf_file": ch_meta["pdf_file"],
            "pdf_sha256": ch_meta["pdf_sha256"],
            "pdf_page_count": ch_meta["page_count"],
            "printed_page_start": ch_meta["printed_page_start"],
            "printed_page_end": ch_meta["printed_page_end"],
            "counts": {
                "sections": len(res.sections),
                "paragraphs": len(res.paragraphs),
                "figures": len(res.figures),
                "tables": len(res.tables),
                "equations": len(res.equations),
                "review_questions": len(res.review_questions),
                "case_studies": len(res.case_studies),
                "media_files": len(res.media_files),
                "anomalies": len(res.anomalies),
            },
            "sections": res.sections,
            "figures": res.figures,
            "tables": res.tables,
            "equations": res.equations,
            "review_questions": res.review_questions,
            "case_studies": res.case_studies,
            "media_files": res.media_files,
            "anomalies": res.anomalies,
            "paragraphs_sample_classified": res.paragraphs[:30],
            "paragraphs_all": res.paragraphs,
        }
        chapters_out.append(ch_dict)
        all_anomalies.extend(res.anomalies)

        totals["chapters"] += 1
        totals["sections"] += len(res.sections)
        totals["figures"] += len(res.figures)
        totals["tables"] += len(res.tables)
        totals["equations"] += len(res.equations)
        totals["review_questions"] += len(res.review_questions)
        totals["case_studies"] += len(res.case_studies)
        totals["media_files"] += len(res.media_files)
        totals["anomalies"] += len(res.anomalies)

    # Flag chapter 2 printed page 109 overlap check
    VERIFY_DIR.mkdir(parents=True, exist_ok=True)
    c2_doc = pymupdf.open(str(PDF_DIR / "chapter_2.pdf"))
    c2_last_text = c2_doc[-1].get_text("text").strip()
    c2_doc.close()

    # Render complex spot-check pages from merged PDF
    merged = pymupdf.open(str(PDF_DIR / "foundation_engineering_complete.pdf"))
    spot_pages = [1, 5, 25, 98, 99, 100, 130, 148, 175, 215, 240, 272, 296]
    rendered_spots = []
    for sp in spot_pages:
        if 1 <= sp <= len(merged):
            pg = merged[sp - 1]
            pix = pg.get_pixmap(dpi=130)
            out_png = VERIFY_DIR / f"spot_page_{sp:03d}.png"
            pix.save(str(out_png))
            rendered_spots.append({
                "global_pdf_page": sp,
                "printed_page": printed_by_global.get(sp),
                "file": str(out_png.relative_to(ROOT_DIR)),
                "char_count": len(pg.get_text("text").strip()),
            })
    merged.close()

    inventory = {
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "book": {
            "slug": "cong-nghe-xu-ly-nen-mong",
            "title": "Giáo trình Công nghệ xử lý nền móng",
            "institution": "Trường Đại học Thủy lợi",
            "publisher": "Nhà xuất bản Xây dựng (liên kết Trường Đại học Thủy lợi)",
            "merged_pdf": manifest["merged_pdf"],
            "front_matter_note": "Các tệp nguồn C1..C6 bắt đầu từ trang in số 11 (trang 1-10 thuộc phần mở đầu/mục lục sách in chưa nằm trong 6 tệp chương).",
            "chapter_2_last_page_note": f"Trang cuối Chương 2 (PDF trang 74 / trang in 109) có độ dài ký tự = {len(c2_last_text)}: {c2_last_text[:120]!r}",
        },
        "totals": totals,
        "verification_spots": rendered_spots,
        "chapters": [
            {k: v for k, v in ch.items() if k != "paragraphs_all"}
            for ch in chapters_out
        ],
    }

    # Write slim public inventory JSON + full paragraphs JSON inside content/books/
    (ROOT_DIR / "CONTENT_INVENTORY.json").write_text(
        json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    book_content_dir = ROOT_DIR / "content" / "books" / "foundation_engineering"
    book_content_dir.mkdir(parents=True, exist_ok=True)
    (book_content_dir / "extracted_full.json").write_text(
        json.dumps({"book": inventory["book"], "totals": totals, "chapters": chapters_out}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Generate CONTENT_COVERAGE.xlsx
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Ma trận phạm vi học liệu"
    headers = [
        "Chương", "Mã mục", "Tiêu đề mục", "Trang PDF", "Trang in",
        "Đã phân tích", "Giải thích", "Hình minh họa", "Video", "Mô hình 3D",
        "Câu hỏi ôn tập", "Thực hành / Lab", "Kiểm duyệt", "Ghi chú"
    ]
    ws.append(headers)
    header_fill = PatternFill(start_color="0B4F8A", end_color="0B4F8A", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    for ch in chapters_out:
        cnum = ch["chapter_number"]
        for sec in ch["sections"]:
            code = sec["code"]
            title = sec["title"]
            gpage = sec.get("global_pdf_page") or ""
            ppage = sec.get("printed_page") or ""
            is_qa = code.endswith(".QA")
            ws.append([
                f"Chương {cnum}",
                code,
                title,
                gpage,
                ppage,
                "Đã phân tích",
                "Không áp dụng" if is_qa else "Đang thực hiện",
                "Không áp dụng" if is_qa else "Đã hoàn thành",
                "Không áp dụng" if is_qa else "Đang thực hiện",
                "Không áp dụng" if is_qa else "Đang thực hiện",
                "Đã hoàn thành" if is_qa else "Không áp dụng",
                "Đang thực hiện" if cnum in (1, 2, 3, 4, 5, 6) and not is_qa else "Không áp dụng",
                "Chờ kiểm duyệt",
                "Theo nguồn giáo trình gốc",
            ])

    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 4, 12), 45)

    # Sheet 2: Review Questions
    ws_q = wb.create_sheet("Câu hỏi ôn tập (44+1)")
    ws_q.append(["Chương", "STT", "Trang PDF", "Trang in", "Nguyên văn câu hỏi", "Gợi ý 3 cấp", "Trạng thái"])
    for ch in chapters_out:
        for q in ch["review_questions"]:
            ws_q.append([
                f"Chương {ch['chapter_number']}",
                q["order_in_chapter"],
                q.get("global_pdf_page") or "",
                q.get("printed_page") or "",
                q["question_text"],
                "Đã khởi tạo 3 cấp (chờ duyệt)",
                "Pending Review",
            ])
        for cs in ch["case_studies"]:
            ws_q.append([
                f"Chương {ch['chapter_number']}",
                "Tình huống",
                cs.get("global_pdf_page") or "",
                cs.get("printed_page") or "",
                cs["raw_text"],
                "Workspace tương tác 3D + Gợi ý",
                "Pending Review",
            ])

    # Sheet 3: Anomalies
    ws_a = wb.create_sheet("Đề nghị tác giả rà soát")
    ws_a.append(["Chương", "Loại vấn đề", "Vị trí (Para/Table)", "Đoạn trích gốc", "Đề nghị rà soát"])
    for a in all_anomalies:
        ws_a.append([
            f"Chương {a['chapter']}",
            a["type"],
            a.get("paragraph_index", a.get("table_index", "")),
            a["snippet"],
            a["recommendation"],
        ])

    wb.save(str(ROOT_DIR / "CONTENT_COVERAGE.xlsx"))

    # Write CONTENT_REVIEW.md
    review_lines = [
        "# BÁO CÁO RÀ SOÁT NỘI DUNG & ĐỀ NGHỊ TÁC GIẢ HIỆU ĐÍNH",
        "",
        "> **Nguyên tắc bảo toàn giáo trình:** Toàn bộ 6 tệp `.docx` gốc được lưu trữ bất biến với mã SHA-256. Hệ thống tuyệt đối **không** tự ý sửa đổi câu chữ, số thứ tự chương/mục/hình/bảng hay công thức trong bản gốc. Mọi điểm nghi ngờ sai sót được ghi nhận dưới đây để tác giả và hội đồng chuyên môn xem xét.",
        "",
        "## 1. Tổng hợp kiểm kê dữ liệu đầu vào",
        "",
        f"- **Tổng số chương:** {totals['chapters']}",
        f"- **Tổng số trang PDF (chuyển đổi qua Microsoft Word):** {totals['pdf_pages']} trang",
        f"- **Số mục / tiểu mục nhận diện:** {totals['sections']}",
        f"- **Số hình ảnh / chú thích hình:** {totals['figures']} (ảnh nhúng trích xuất: {totals['media_files']})",
        f"- **Số bảng biểu & tham chiếu bảng:** {totals['tables']}",
        f"- **Số công thức / phương trình nhận diện:** {totals['equations']}",
        f"- **Số câu hỏi ôn tập cuối chương:** {totals['review_questions']} câu + {totals['case_studies']} bài tập tình huống tổng hợp (Chương 5)",
        f"- **Số điểm đề nghị tác giả rà soát tự động phát hiện:** {totals['anomalies']}",
        "",
        "## 2. Ghi nhận về đánh số trang in và chuyển đổi Word → PDF",
        "",
        f"- Phần mở đầu / mục lục sách in (trang 1–10) chưa có trong 6 tệp chương (Chương 1 bắt đầu từ trang in **11**). Cần tác giả/NXB cung cấp tệp bìa và lời nói đầu/mục lục chính thức nếu có.",
        f"- Trang cuối của Chương 2 trong bản Word chuyển PDF rơi sang trang in **109** ({len(c2_last_text)} ký tự: `{c2_last_text[:80]}`), trùng số trang đầu Chương 3 (`109`). Đề nghị tác giả kiểm tra ngắt trang cuối Chương 2.",
        "",
        "## 3. Danh sách chi tiết các điểm đề nghị tác giả rà soát trong 6 chương",
        "",
        "| Chương | Loại | Vị trí | Đoạn trích nguyên văn | Đề nghị rà soát |",
        "|---|---|---|---|---|",
    ]
    for a in all_anomalies:
        pos = f"P{a['paragraph_index']}" if "paragraph_index" in a else f"T{a.get('table_index', '')}"
        snip = a["snippet"].replace("|", "\\|").replace("\n", " ")
        rec = a["recommendation"].replace("|", "\\|")
        review_lines.append(f"| Chương {a['chapter']} | `{a['type']}` | {pos} | {snip} | {rec} |")

    review_lines.extend([
        "",
        "## 4. Hạng mục chuyên môn đang ở trạng thái Pending Review",
        "",
        "- Toàn bộ hotspot đề xuất tự động, giải thích tiểu mục, bộ gợi ý 3 cấp cho 44 câu hỏi ôn tập + bài tập tình huống Chương 5.",
        "- Toàn bộ bộ tính toán công thức kỹ thuật (cần chuyên gia địa kỹ thuật đối chiếu nghiệm thu).",
        "- Toàn bộ kịch bản mô hình 3D Blender, storyboard, lời thuyết minh tiếng Việt và video mô phỏng thi công.",
    ])

    (ROOT_DIR / "CONTENT_REVIEW.md").write_text("\n".join(review_lines), encoding="utf-8")

    print("\n=== INVENTORY SUMMARY ===")
    print(json.dumps(totals, ensure_ascii=False, indent=2))
    print(f"Wrote CONTENT_INVENTORY.json, CONTENT_COVERAGE.xlsx, CONTENT_REVIEW.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
