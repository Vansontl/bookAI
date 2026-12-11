"""Exporters for Teaching Studio (.pptx, .docx, .pdf, QR SVG) and Admin (.xlsx)."""
from __future__ import annotations

import io
from pathlib import Path
from typing import Any

import openpyxl
import qrcode
import qrcode.image.svg
from docx import Document as DocxDocument
from openpyxl.styles import Alignment, Font, PatternFill
from pptx import Presentation
from pptx.util import Inches, Pt
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


def _register_unicode_pdf_fonts() -> tuple[str, str]:
    """Register Unicode TrueType font (Vietnamese diacritics safe) for ReportLab PDF export."""
    registered = set(pdfmetrics.getRegisteredFontNames())
    if "TLU-Sans" in registered and "TLU-Sans-Bold" in registered:
        return "TLU-Sans", "TLU-Sans-Bold"
    candidates = [
        (Path(r"C:\Windows\Fonts\arial.ttf"), Path(r"C:\Windows\Fonts\arialbd.ttf")),
        (Path(r"C:\Windows\Fonts\tahoma.ttf"), Path(r"C:\Windows\Fonts\tahomabd.ttf")),
        (Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"), Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")),
    ]
    for reg_path, bold_path in candidates:
        if reg_path.is_file():
            try:
                pdfmetrics.registerFont(TTFont("TLU-Sans", str(reg_path)))
                if bold_path.is_file():
                    pdfmetrics.registerFont(TTFont("TLU-Sans-Bold", str(bold_path)))
                    return "TLU-Sans", "TLU-Sans-Bold"
                return "TLU-Sans", "TLU-Sans"
            except Exception:
                continue
    return "Helvetica", "Helvetica-Bold"


def generate_qr_svg(url: str) -> str:
    factory = qrcode.image.svg.SvgPathImage
    img = qrcode.make(url, image_factory=factory)
    buf = io.BytesIO()
    img.save(buf)
    return buf.getvalue().decode("utf-8")


def export_lesson_to_pptx(lesson_title: str, book_title: str, items: list[dict[str, Any]], out_path: Path, base_web_url: str = "http://localhost:5173") -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Title slide
    title_slide = prs.slides.add_slide(prs.slide_layouts[0])
    title_slide.shapes.title.text = lesson_title
    title_slide.placeholders[1].text = (
        f"Giáo trình: {book_title}\n"
        "Xuất từ TLU SmartBook Studio – Teaching Studio\n"
        "Lưu ý kỹ thuật: Mô hình 3D WebGL tương tác được liên kết qua URL/QR (PowerPoint không nhúng trực tiếp engine WebGL trên mọi phiên bản)."
    )

    for idx, item in enumerate(items, 1):
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = f"{idx}. {item.get('title', 'Học liệu bài giảng')}"
        tf = slide.placeholders[1].text_frame
        tf.word_wrap = True
        p0 = tf.paragraphs[0]
        p0.text = f"Loại học liệu: {item.get('item_type', 'page')} | Tham chiếu: {item.get('source_ref', 'Giáo trình gốc')}"
        p0.font.size = Pt(16)
        p0.font.bold = True

        desc = item.get("summary") or item.get("description") or "Xem chi tiết trực tiếp trên trình đọc sách điện tử."
        p1 = tf.add_paragraph()
        p1.text = desc
        p1.font.size = Pt(14)

        if item.get("link_path"):
            p2 = tf.add_paragraph()
            p2.text = f"Liên kết mở trực tiếp: {base_web_url}{item['link_path']}"
            p2.font.size = Pt(13)

        # Attach image if local file exists
        img_rel = item.get("image_path")
        if img_rel:
            img_abs = (Path(__file__).resolve().parent.parent.parent.parent / img_rel.lstrip("/")).resolve()
            if img_abs.exists() and img_abs.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}:
                try:
                    slide.shapes.add_picture(str(img_abs), Inches(8.2), Inches(2.0), width=Inches(4.5))
                except Exception:
                    pass

        notes_slide = slide.notes_slide
        notes_slide.notes_text_frame.text = (
            f"Ghi chú giảng viên – Mục {idx}: {item.get('title', '')}\n"
            f"Nguồn: {item.get('source_ref', '')}\n"
            f"Ghi chú giảng dạy: {item.get('speaker_notes', desc)}"
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    return out_path


def export_lesson_to_docx(lesson_title: str, book_title: str, items: list[dict[str, Any]], out_path: Path) -> Path:
    doc = DocxDocument()
    doc.add_heading(lesson_title, level=0)
    doc.add_paragraph(f"Giáo trình nguồn: {book_title}")
    doc.add_paragraph("Tài liệu bài giảng xuất từ TLU SmartBook Studio (bảo toàn nguồn gốc).")
    for idx, item in enumerate(items, 1):
        doc.add_heading(f"{idx}. {item.get('title', 'Học liệu')}", level=1)
        doc.add_paragraph(f"Loại: {item.get('item_type', 'page')} | Tham chiếu: {item.get('source_ref', '')}")
        if item.get("summary") or item.get("description"):
            doc.add_paragraph(item.get("summary") or item.get("description"))
        if item.get("speaker_notes"):
            doc.add_paragraph(f"Ghi chú giảng viên: {item['speaker_notes']}")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_path))
    return out_path


def export_lesson_to_pdf(lesson_title: str, book_title: str, items: list[dict[str, Any]], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    font_reg, font_bold = _register_unicode_pdf_fonts()
    c = canvas.Canvas(str(out_path), pagesize=A4)
    y = 790
    c.setFont(font_bold, 14)
    c.drawString(50, y, lesson_title[:80])
    y -= 24
    c.setFont(font_reg, 10)
    c.drawString(50, y, f"Giáo trình: {book_title[:90]}")
    y -= 30
    for idx, item in enumerate(items, 1):
        if y < 90:
            c.showPage()
            y = 790
        c.setFont(font_bold, 11)
        c.drawString(50, y, f"{idx}. {str(item.get('title', ''))[:85]}")
        y -= 16
        c.setFont(font_reg, 9)
        c.drawString(65, y, f"Loại: {item.get('item_type')} | Nguồn: {str(item.get('source_ref', ''))[:70]}")
        y -= 14
        desc = str(item.get("summary") or item.get("description") or "")[:100]
        c.drawString(65, y, desc)
        y -= 22
    c.save()
    return out_path


def export_review_workbook(
    out_path: Path,
    hotspots: list[dict[str, Any]],
    simulations: list[dict[str, Any]],
    calculations: list[dict[str, Any]],
    review_questions: list[dict[str, Any]],
    practice_questions: list[dict[str, Any]],
) -> Path:
    wb = openpyxl.Workbook()
    header_fill = PatternFill(start_color="0B4F8A", end_color="0B4F8A", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    def add_sheet(title: str, cols: list[str], rows: list[list[Any]], first: bool = False):
        ws = wb.active if first else wb.create_sheet(title)
        if first:
            ws.title = title
        ws.append(cols)
        for ci in range(1, len(cols) + 1):
            cell = ws.cell(row=1, column=ci)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        for r in rows:
            ws.append(r)

    add_sheet(
        "Hotspots",
        ["ID", "Trang PDF", "Trang in", "Loại", "Văn bản neo", "Nguồn", "Trạng thái"],
        [[h["id"], h["pdf_page_index"], h.get("printed_page_number"), h["hotspot_type"], h["anchor_text"][:80], h.get("source_ref"), h["status"]] for h in hotspots],
        first=True,
    )
    add_sheet(
        "Mô phỏng 3D",
        ["Slug", "Tên", "Chương", "Cấp độ", "Số bước", "Trạng thái"],
        [[s["slug"], s["title"], s.get("chapter_number"), s["level_badge"], len(s.get("steps_json", [])), s["status"]] for s in simulations],
    )
    add_sheet(
        "Công thức tính toán",
        ["ID", "Chương", "Tham chiếu", "Tên", "Số tham số", "Số test kiểm chứng"],
        [[c["module_id"], c["chapter_number"], c["equation_ref"], c["title_vi"], len(c["parameters"]), len(c["worked_tests"])] for c in calculations],
    )
    add_sheet(
        "Câu hỏi ôn tập gốc",
        ["Chương", "STT", "Trang PDF", "Trang in", "Nguyên văn câu hỏi", "Trạng thái"],
        [[q.get("chapter_number"), q["order_in_chapter"], q.get("pdf_page_index"), q.get("printed_page_number"), q["question_text"], q["review_status"]] for q in review_questions],
    )
    add_sheet(
        "Ngân hàng luyện tập",
        ["ID", "Chương", "Loại", "Câu hỏi", "Nguồn", "AI tạo", "Trạng thái"],
        [[pq["id"], pq.get("chapter_number"), pq["question_type"], pq["prompt"], pq.get("source_ref"), pq.get("is_ai_generated"), pq["status"]] for pq in practice_questions],
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(out_path))
    return out_path
