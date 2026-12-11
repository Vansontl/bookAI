"""Seed TLU SmartBook Studio database with Organization, RBAC, Settings,
and Book 1: Giáo trình Công nghệ xử lý nền móng (all 6 chapters verbatim).
"""
from __future__ import annotations

import json
import os
import re
import secrets
import sys
from pathlib import Path
from typing import Any

import pymupdf
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from services.api.app.auth import hash_password  # noqa: E402
from services.api.app.config import settings  # noqa: E402
from services.api.app.database import SessionLocal, init_db  # noqa: E402
from services.api.app.models import (  # noqa: E402
    AcademicUnit,
    AssetLibraryItem,
    Assignment,
    AuthorReviewFlag,
    Book,
    BookVersion,
    CaseStudy,
    Chapter,
    ClassMember,
    Classroom,
    ConceptMap,
    Course,
    CourseBook,
    CoverageItem,
    Department,
    Equation,
    Figure,
    GlossaryTerm,
    Hotspot,
    LessonPlan,
    Organization,
    Page,
    PracticeQuestion,
    Profile,
    Resource,
    ResourceLink,
    ReviewQuestion,
    Role,
    RoleAssignment,
    Section,
    Simulation,
    SourceFile,
    SystemSetting,
    TableCatalog,
    User,
)
from services.api.app.routers.system import DEFAULT_BRANDING  # noqa: E402
from services.knowledge_engine.assistant import normalize_vi  # noqa: E402
from scripts.seed_content_data import (  # noqa: E402
    ASSET_LIBRARY_CATALOG,
    CHAPTER_MIND_MAPS,
    GLOSSARY_TERMS,
    PRACTICE_QUESTIONS,
    SIMULATIONS_CATALOG,
    build_three_level_hints,
)


def create_honest_temporary_cover(out_path: Path) -> None:
    """Create a clearly labeled temporary cover (never forging official publisher artwork)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    w, h = 720, 1020
    img = Image.new("RGB", (w, h), "#0B4F8A")
    draw = ImageDraw.Draw(img)

    # Geometric blueprint grid accent
    for x in range(0, w, 40):
        draw.line([(x, 0), (x, h)], fill="#125B9A", width=1)
    for y in range(0, h, 40):
        draw.line([(0, y), (w, y)], fill="#125B9A", width=1)

    # Spine shadow + clean white central card
    draw.rectangle([0, 0, 26, h], fill="#07345C")
    draw.rounded_rectangle([54, 60, w - 44, h - 60], radius=18, fill="#FFFFFF", outline="#93C5FD", width=3)

    # Top warning banner clearly stating temporary cover
    draw.rectangle([54, 60, w - 44, 118], fill="#FEF3C7", outline="#F59E0B", width=2)

    # Paste TLU logo
    logo_path = ROOT_DIR / "storage" / "images" / "tlu_logo.png"
    if logo_path.exists():
        logo = Image.open(logo_path).convert("RGBA")
        logo.thumbnail((150, 150))
        img.paste(logo, ((w - logo.width) // 2, 145), logo)

    try:
        font_banner = ImageFont.truetype("arialbd.ttf", 17)
        font_title = ImageFont.truetype("arialbd.ttf", 34)
        font_sub = ImageFont.truetype("arial.ttf", 20)
        font_small = ImageFont.truetype("arial.ttf", 16)
    except Exception:
        font_banner = font_title = font_sub = font_small = ImageFont.load_default()

    draw.text((84, 78), "BÌA TẠM HỌC LIỆU SỐ – CHƯA CÓ BÌA XUẤT BẢN CHÍNH THỨC", fill="#92400E", font=font_banner)
    draw.text((130, 325), "TRƯỜNG ĐẠI HỌC THỦY LỢI", fill="#1E3A5F", font=font_sub)
    draw.text((120, 395), "GIÁO TRÌNH", fill="#0B4F8A", font=font_title)
    draw.text((100, 445), "CÔNG NGHỆ XỬ LÝ", fill="#0B4F8A", font=font_title)
    draw.text((175, 495), "NỀN MÓNG", fill="#0B4F8A", font=font_title)

    draw.line([(120, 575), (w - 120, 575)], fill="#0EA5E9", width=4)
    draw.text((115, 610), "Phiên bản điện tử tương tác 3D – 6 Chương", fill="#334155", font=font_sub)
    draw.text((115, 650), "Bảo toàn nguyên bản nguồn giáo trình (2026)", fill="#475569", font=font_small)

    draw.text((95, 815), "Đơn vị liên kết: Trường Đại học Thủy lợi", fill="#475569", font=font_small)
    draw.text((95, 845), "175 Tây Sơn, phường Kim Liên, Hà Nội", fill="#475569", font=font_small)
    draw.text((95, 895), "Nhóm phát triển: PentaMind | GVHD: TS. Nguyễn Văn Sơn, PGS.TS. Đồng Kim Hạnh", fill="#64748B", font=font_small)

    img.save(str(out_path))


def match_equation_module(chapter_num: int, eq_num: str | None, ctx: str) -> str | None:
    low = (ctx or "").lower()
    if eq_num == "(1.1)" or "hazen" in low:
        return "ch1_hazen_permeability"
    if eq_num == "(1.2)":
        return "ch1_strip_bearing"
    if eq_num == "(1.3)":
        return "ch1_raft_settlement"
    if eq_num in {"(1.4)", "(1.5)"}:
        return "ch1_pile_tcvn"
    if chapter_num == 3 and eq_num in {"(3.1)", "(3.3)", "(3.4)", "(3.6)", "(3.7)"}:
        return "ch3_grout_curtain"
    if chapter_num == 4 and eq_num in {"(4.1)", "(4.2)", "(4.3)"}:
        return "ch4_pile_driving"
    if chapter_num == 4 and eq_num in {"(4.11)", "(4.12)", "(4.13)"}:
        return "ch4_static_pile_press"
    if chapter_num == 5 and eq_num in {"(5.1)", "(5.2)", "(5.3)", "(5.4)", "(5.5)", "(5.6)", "(5.7)", "(5.8)", "(5.9)"}:
        return "ch5_cantilever_sheet_pile"
    if chapter_num == 5 and eq_num in {"(5.10)", "(5.11)", "(5.12)", "(5.13)", "(5.14)", "(5.15)", "(5.16)", "(5.17)", "(5.18)", "(5.19)"}:
        return "ch5_underwater_seal_plug"
    return None


def main() -> int:
    init_db()
    db = SessionLocal()
    try:
        # 1. Roles
        role_defs = [
            ("guest", "Khách xem nội dung công khai"),
            ("student", "Sinh viên"),
            ("lecturer", "Giảng viên"),
            ("author", "Tác giả giáo trình"),
            ("editor", "Biên tập viên học liệu"),
            ("reviewer", "Chuyên gia thẩm định"),
            ("producer", "Nhân viên sản xuất 3D Blender"),
            ("unit_admin", "Quản trị viên đơn vị"),
            ("system_admin", "Quản trị viên toàn hệ thống"),
        ]
        role_map: dict[str, Role] = {}
        for rname, rdesc in role_defs:
            r = db.query(Role).filter(Role.name == rname).first()
            if not r:
                r = Role(name=rname, description=rdesc)
                db.add(r)
                db.flush()
            role_map[rname] = r

        # 2. Organization Hierarchy
        org = db.query(Organization).filter(Organization.code == "TLU").first()
        if not org:
            org = Organization(code="TLU", name="Trường Đại học Thủy lợi", address="175 Tây Sơn, phường Kim Liên, Hà Nội")
            db.add(org)
            db.flush()

        unit = db.query(AcademicUnit).filter(AcademicUnit.code == "KCT").first()
        if not unit:
            unit = AcademicUnit(organization_id=org.id, code="KCT", name="Khoa Công trình")
            db.add(unit)
            db.flush()

        dept_geo = db.query(Department).filter(Department.code == "BM_DKT").first()
        if not dept_geo:
            dept_geo = Department(academic_unit_id=unit.id, code="BM_DKT", name="Bộ môn Địa kỹ thuật")
            db.add(dept_geo)
            db.flush()

        dept_cm = db.query(Department).filter(Department.code == "BM_QLXD").first()
        if not dept_cm:
            dept_cm = Department(academic_unit_id=unit.id, code="BM_QLXD", name="Bộ môn Quản lý & Pháp luật Xây dựng")
            db.add(dept_cm)
            db.flush()

        course_fe = db.query(Course).filter(Course.course_code == "CTN301").first()
        if not course_fe:
            course_fe = Course(department_id=dept_geo.id, course_code="CTN301", name="Công nghệ xử lý nền móng", credits=3, domain="foundation_engineering")
            db.add(course_fe)
            db.flush()

        course_law = db.query(Course).filter(Course.course_code == "QLXD201").first()
        if not course_law:
            course_law = Course(department_id=dept_cm.id, course_code="QLXD201", name="Pháp luật & An toàn Thi công Xây dựng", credits=2, domain="construction_law")
            db.add(course_law)
            db.flush()

        # 3. Default Users (passwords loaded from environment or generated randomly on init)
        def _seed_pw(env_name: str, email: str) -> str:
            val = os.environ.get(env_name, "").strip()
            if not val:
                val = secrets.token_urlsafe(12)
                print(f"[SEED] Generated initial password for {email} (set {env_name} in .env to override).")
            return val

        accounts = [
            ("admin@tlu.edu.vn", _seed_pw("SEED_ADMIN_PASSWORD", "admin@tlu.edu.vn"), "Quản trị viên Hệ thống TLU", ["system_admin", "lecturer", "reviewer"]),
            ("lecturer@tlu.edu.vn", _seed_pw("SEED_LECTURER_PASSWORD", "lecturer@tlu.edu.vn"), "Giảng viên Bộ môn Địa kỹ thuật", ["lecturer", "author", "editor", "producer"]),
            ("reviewer@tlu.edu.vn", _seed_pw("SEED_REVIEWER_PASSWORD", "reviewer@tlu.edu.vn"), "Chuyên gia Thẩm định Chuyên môn", ["reviewer"]),
            ("student@tlu.edu.vn", _seed_pw("SEED_STUDENT_PASSWORD", "student@tlu.edu.vn"), "Nguyễn Minh Hoàng (SV K64)", ["student"]),
        ]
        user_map: dict[str, User] = {}
        for email, pwd, full_name, rlist in accounts:
            u = db.query(User).filter(User.email == email).first()
            if not u:
                u = User(email=email, password_hash=hash_password(pwd), full_name=full_name)
                db.add(u)
                db.flush()
                db.add(Profile(user_id=u.id, organization_id=org.id, department_id=dept_geo.id))
                for rn in rlist:
                    db.add(RoleAssignment(user_id=u.id, role_id=role_map[rn].id, scope_type="global", scope_id="global"))
            user_map[email] = u

        # 4. System Settings (Configurable platform identity & branding)
        if not db.query(SystemSetting).filter(SystemSetting.key == "branding_config").first():
            db.add(SystemSetting(key="branding_config", value_json=DEFAULT_BRANDING, updated_by=user_map["admin@tlu.edu.vn"].id))

        # 5. Asset Library Items
        for code, name, cat, desc, dims in ASSET_LIBRARY_CATALOG:
            if not db.query(AssetLibraryItem).filter(AssetLibraryItem.code == code).first():
                db.add(AssetLibraryItem(code=code, name=name, category=cat, description=desc, dimensions_json=dims))

        # 6. Book 1: Giáo trình Công nghệ xử lý nền móng
        book_slug = "cong-nghe-xu-ly-nen-mong"
        book = db.query(Book).filter(Book.slug == book_slug).first()
        if book:
            print("Book 1 already seeded; skipping duplicate book seed.")
            db.commit()
            return 0

        cover_rel = "storage/images/foundation_engineering/cover_temp.png"
        create_honest_temporary_cover(ROOT_DIR / cover_rel)

        manifest = json.loads((ROOT_DIR / "storage/pdf/foundation_engineering/conversion_manifest.json").read_text(encoding="utf-8"))
        extracted = json.loads((ROOT_DIR / "content/books/foundation_engineering/extracted_full.json").read_text(encoding="utf-8"))

        book = Book(
            slug=book_slug,
            title="Giáo trình Công nghệ xử lý nền móng",
            subtitle="Môn học Công nghệ xử lý nền móng – Trường Đại học Thủy lợi",
            domain="foundation_engineering",
            language="vi",
            authors_json=["Bộ môn Địa kỹ thuật – Trường Đại học Thủy lợi"],
            publisher_info_json={
                "publisher": "Nhà xuất bản Xây dựng (liên kết Trường Đại học Thủy lợi)",
                "director_editor_in_chief": "NGÔ ĐỨC VINH",
                "editor": "ĐINH THỊ PHƯỢNG",
                "electronic_typesetting": "NGUYỄN PHƯƠNG ANH",
                "proofreader": "ĐINH THỊ PHƯỢNG",
                "cover_designer": "VŨ THỊ BÌNH MINH",
                "partner": "Trường Đại học Thủy lợi – 175 Tây Sơn, phường Kim Liên, Hà Nội",
                "year": 2026,
            },
            description=(
                "Giáo trình điện tử 3D tương tác bảo toàn nguyên bản 6 chương: "
                "(1) Những vấn đề chung về nền móng; (2) Công nghệ xử lý nền yếu; "
                "(3) Công nghệ xử lý nền thấm; (4) Công nghệ thi công móng cọc; "
                "(5) Giải pháp bảo vệ hố móng; (6) Ứng dụng công nghệ trong thi công nền móng."
            ),
            learning_objectives_json=[
                "Hiểu bản chất ba pha của đất, phân biệt nền yếu, nền thấm và các loại móng nông/sâu.",
                "Nắm vững nguyên lý, thiết bị, trình tự thi công và kiểm soát chất lượng các công nghệ xử lý nền yếu & nền thấm.",
                "Vận dụng quy trình thi công, nghiệm thu móng cọc (đóng, ép, rung, khoan nhồi, cọc thép) và bảo vệ hố móng đô thị.",
                "Tiếp cận quy trình số hóa BIM 3D/4D, phân tích giai đoạn PLAXIS, quan trắc IoT, DMS và Digital Twin công trường.",
            ],
            cover_image_url="/" + cover_rel,
            cover_is_official=False,
            access_scope="authenticated",
            status="published",
        )
        db.add(book)
        db.flush()
        db.add(CourseBook(course_id=course_fe.id, book_id=book.id, is_primary=True))

        merged_info = manifest["merged_pdf"]
        ver = BookVersion(
            book_id=book.id,
            version_label="v2026.02",
            status="published",
            approved_pdf_path="storage/pdf/foundation_engineering/foundation_engineering_complete.pdf",
            approved_pdf_sha256=merged_info["sha256"],
            total_pdf_pages=merged_info["total_pages"],
            total_chapters=6,
            printed_page_note=extracted["book"]["front_matter_note"],
            is_current=True,
        )
        db.add(ver)
        db.flush()

        # Source files SHA-256 immutable records
        for ch_m in manifest["chapters"]:
            db.add(
                SourceFile(
                    book_version_id=ver.id,
                    chapter_number=ch_m["chapter"],
                    filename=ch_m["source_docx"],
                    storage_path=f"source_documents/foundation_engineering/{ch_m['source_docx']}",
                    mime_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    file_size_bytes=ch_m["source_size_bytes"],
                    sha256_hash=ch_m["source_sha256"],
                    is_immutable=True,
                    imported_by=user_map["admin@tlu.edu.vn"].id,
                )
            )

        # Open merged PDF once to index full text of all 296 pages
        merged_pdf = pymupdf.open(str(ROOT_DIR / ver.approved_pdf_path))
        page_map_by_num = {pm["global_pdf_page"]: pm for pm in manifest["page_map"]}

        ch_by_num: dict[int, Chapter] = {}
        page_by_num: dict[int, Page] = {}
        page_offset = 0
        for ch_m, ch_ext in zip(manifest["chapters"], extracted["chapters"]):
            cnum = ch_ext["chapter_number"]
            p_start = page_offset + 1
            p_end = page_offset + ch_m["page_count"]
            page_offset = p_end
            ch = Chapter(
                book_version_id=ver.id,
                chapter_number=cnum,
                title=ch_ext["title"],
                summary=ch_ext["paragraphs_sample_classified"][0]["text"][:280] if ch_ext["paragraphs_sample_classified"] else None,
                pdf_page_start=p_start,
                pdf_page_end=p_end,
                printed_page_start=ch_m["printed_page_start"],
                printed_page_end=ch_m["printed_page_end"],
            )
            db.add(ch)
            db.flush()
            ch_by_num[cnum] = ch

            for gp in range(p_start, p_end + 1):
                pm = page_map_by_num[gp]
                raw_txt = merged_pdf[gp - 1].get_text("text")
                pg_rec = Page(
                    book_version_id=ver.id,
                    chapter_id=ch.id,
                    pdf_page_index=gp,
                    printed_page_number=pm["printed_page"],
                    width_pt=pm["width"],
                    height_pt=pm["height"],
                    text_content=raw_txt,
                    text_normalized=normalize_vi(raw_txt),
                )
                db.add(pg_rec)
                db.flush()
                page_by_num[gp] = pg_rec

        merged_pdf.close()

        # Simulations first so resources & hotspots can link to them
        sim_by_slug: dict[str, Simulation] = {}
        sim_res_by_ch: dict[int, list[Resource]] = {}
        for sim_d in SIMULATIONS_CATALOG:
            s = Simulation(
                slug=sim_d["slug"],
                title=sim_d["title"],
                book_id=book.id,
                chapter_number=sim_d["chapter_number"],
                simulation_level=sim_d["simulation_level"],
                level_badge=sim_d["level_badge"],
                domain="foundation_engineering",
                description=sim_d["description"],
                steps_json=sim_d["steps"],
                parameters_json=sim_d["parameters"],
                simplification_note=sim_d["simplification_note"],
                source_ref=sim_d["source_ref"],
                status="pending_review",
            )
            db.add(s)
            db.flush()
            sim_by_slug[s.slug] = s

            r = Resource(
                slug=f"sim-res-{s.slug}",
                title=f"Mô phỏng 3D tương tác: {s.title}",
                resource_type="model_3d",
                domain="foundation_engineering",
                category="simulations",
                description=s.description,
                body_json={"simulation_slug": s.slug, "level_badge": s.level_badge, "steps": s.steps_json, "simplification_note": s.simplification_note},
                source_citation=s.source_ref,
                is_ai_generated=True,
                ai_label="Học liệu mô phỏng 3D giáo dục – Chờ kiểm duyệt chuyên môn",
                status="pending_review",
                created_by=user_map["lecturer@tlu.edu.vn"].id,
            )
            db.add(r)
            db.flush()
            sim_res_by_ch.setdefault(s.chapter_number, []).append(r)

        # Sections, Figures, Tables, Equations, Review Questions, Case Study, Hotspots, Coverage
        for ch_ext in extracted["chapters"]:
            cnum = ch_ext["chapter_number"]
            ch = ch_by_num[cnum]
            is_qa_flag = False
            for s_i, sec_d in enumerate(ch_ext["sections"]):
                gpage = sec_d.get("global_pdf_page") or ch.pdf_page_start
                sec = Section(
                    chapter_id=ch.id,
                    code=sec_d["code"],
                    title=sec_d["title"],
                    level=sec_d["level"],
                    sort_order=s_i,
                    pdf_page_index=gpage,
                    printed_page_number=sec_d.get("printed_page"),
                    bbox_json=sec_d.get("bbox"),
                )
                db.add(sec)
                db.flush()

                is_qa = sec.code.endswith(".QA")
                db.add(
                    CoverageItem(
                        book_version_id=ver.id,
                        section_id=sec.id,
                        analyzed_status="done",
                        explanation_status="not_applicable" if is_qa else "done",
                        figure_status="not_applicable" if is_qa else "done",
                        video_status="not_applicable" if is_qa else ("in_progress" if cnum in {2, 3, 4, 5} else "not_applicable"),
                        model3d_status="not_applicable" if is_qa else "done",
                        question_status="done" if is_qa else "not_applicable",
                        lab_status="not_applicable" if is_qa else "done",
                        review_status="pending_review",
                    )
                )

                # Attach a curated hotspot to main level-2 & selected level-3 sections
                if sec.level <= 3 and sec.bbox_json and gpage in page_by_num and not is_qa:
                    linked_sim_res = sim_res_by_ch.get(cnum, [])
                    res_ids = [linked_sim_res[0].id] if linked_sim_res else []
                    # Create section explanation resource
                    exp_r = Resource(
                        slug=f"exp-{book_slug}-c{cnum}-{s_i}",
                        title=f"Giải thích & tóm tắt nguyên lý: {sec.code} {sec.title[:80]}",
                        resource_type="explanation",
                        domain="foundation_engineering",
                        category="explanations",
                        description=f"Hướng dẫn hiểu bản chất kỹ thuật mục {sec.code} ({sec.title}) dựa theo giáo trình gốc.",
                        body_json={
                            "section_code": sec.code,
                            "section_title": sec.title,
                            "study_focus": f"Nắm vững nguyên lý, phạm vi áp dụng và các chỉ tiêu kiểm tra nghiệm thu nêu tại Mục {sec.code}.",
                            "note": "Nội dung giải thích bổ trợ không thay thế văn bản gốc của giáo trình.",
                        },
                        source_citation=f"Chương {cnum}, Mục {sec.code} (PDF tr. {gpage})",
                        is_ai_generated=True,
                        ai_label="Học liệu giải thích bổ trợ – Chờ kiểm duyệt",
                        status="pending_review",
                        created_by=user_map["lecturer@tlu.edu.vn"].id,
                    )
                    db.add(exp_r)
                    db.flush()
                    res_ids.insert(0, exp_r.id)
                    x, y, w_b, h_b = sec.bbox_json
                    db.add(
                        Hotspot(
                            book_id=book.id,
                            book_version_id=ver.id,
                            page_id=page_by_num[gpage].id,
                            section_id=sec.id,
                            pdf_page_index=gpage,
                            printed_page_number=sec.printed_page_number,
                            anchor_text=f"{sec.code}. {sec.title}",
                            x=x,
                            y=y,
                            w=min(0.65, max(0.18, w_b)),
                            h=max(0.028, h_b),
                            hotspot_type="model_3d" if linked_sim_res else "explanation",
                            resource_ids_json=res_ids,
                            explanation=f"Mở mô hình 3D & giải thích trực quan cho Mục {sec.code}.",
                            source_ref=f"Chương {cnum}, Mục {sec.code}",
                            status="pending_review",
                            created_by=user_map["lecturer@tlu.edu.vn"].id,
                        )
                    )

            # Figures
            for f_i, fig_d in enumerate(ch_ext["figures"]):
                gpage = fig_d.get("global_pdf_page") or ch.pdf_page_start
                img_urls = [f"/storage/images/foundation_engineering/{m}" for m in fig_d.get("media_files", [])]
                fig = Figure(
                    book_version_id=ver.id,
                    chapter_id=ch.id,
                    figure_code=fig_d["figure_code"],
                    caption=fig_d["caption"],
                    pdf_page_index=gpage,
                    printed_page_number=fig_d.get("printed_page"),
                    bbox_json=fig_d.get("bbox"),
                    extracted_image_paths_json=img_urls,
                )
                db.add(fig)
                db.flush()
                if fig.bbox_json and gpage in page_by_num:
                    fig_res = Resource(
                        slug=f"fig-{book_slug}-c{cnum}-{f_i}",
                        title=fig.caption[:140],
                        resource_type="figure",
                        domain="foundation_engineering",
                        category="original_figures",
                        description=f"Hình ảnh nguyên bản trích từ giáo trình: {fig.caption}",
                        body_json={"images": img_urls, "caption": fig.caption},
                        media_url=img_urls[0] if img_urls else None,
                        source_citation=f"Chương {cnum}, {fig.figure_code} (PDF tr. {gpage})",
                        is_ai_generated=False,
                        ai_label="Hình ảnh nguyên bản giáo trình",
                        status="approved",
                        created_by=user_map["admin@tlu.edu.vn"].id,
                    )
                    db.add(fig_res)
                    db.flush()
                    x, y, w_b, h_b = fig.bbox_json
                    db.add(
                        Hotspot(
                            book_id=book.id,
                            book_version_id=ver.id,
                            page_id=page_by_num[gpage].id,
                            pdf_page_index=gpage,
                            printed_page_number=fig.printed_page_number,
                            anchor_text=fig.caption[:160],
                            x=x,
                            y=y,
                            w=min(0.65, max(0.18, w_b)),
                            h=max(0.026, h_b),
                            hotspot_type="figure",
                            resource_ids_json=[fig_res.id],
                            explanation=f"Phóng to hình gốc & xem chú thích kỹ thuật: {fig.figure_code}",
                            source_ref=f"Chương {cnum}, {fig.figure_code}",
                            status="approved",
                            created_by=user_map["admin@tlu.edu.vn"].id,
                        )
                    )

            # Tables
            for tbl_d in ch_ext["tables"]:
                db.add(
                    TableCatalog(
                        book_version_id=ver.id,
                        chapter_id=ch.id,
                        table_code=tbl_d["table_code"],
                        caption=tbl_d["caption"],
                        pdf_page_index=tbl_d.get("global_pdf_page"),
                        printed_page_number=tbl_d.get("printed_page"),
                        preview_rows_json=tbl_d.get("preview_rows", []),
                        bbox_json=tbl_d.get("bbox"),
                    )
                )

            # Equations + Formula Tool Hotspots
            for eq_i, eq_d in enumerate(ch_ext["equations"]):
                eq_num = eq_d.get("equation_number")
                calc_id = match_equation_module(cnum, eq_num, eq_d.get("context_text", ""))
                gpage = eq_d.get("global_pdf_page") or ch.pdf_page_start
                eq_rec = Equation(
                    book_version_id=ver.id,
                    chapter_id=ch.id,
                    equation_number=eq_num,
                    context_text=eq_d.get("context_text"),
                    calculation_module_id=calc_id,
                    pdf_page_index=gpage,
                    printed_page_number=eq_d.get("printed_page"),
                    bbox_json=eq_d.get("bbox"),
                )
                db.add(eq_rec)
                db.flush()
                if calc_id and eq_rec.bbox_json and gpage in page_by_num:
                    calc_res = Resource(
                        slug=f"calc-{book_slug}-c{cnum}-{eq_i}-{calc_id}",
                        title=f"Công cụ giải thích & tính toán {eq_num or 'Công thức'}",
                        resource_type="formula_tool",
                        domain="foundation_engineering",
                        category="formulas",
                        description=f"Giải thích biến số, đơn vị, giả thiết và chạy tính kiểm chứng cho {eq_num}.",
                        body_json={"calculation_module_id": calc_id, "equation_number": eq_num},
                        source_citation=f"Chương {cnum}, {eq_num or 'Công thức'} (PDF tr. {gpage})",
                        is_ai_generated=True,
                        ai_label="Công cụ tính toán đối chiếu giáo trình – Chờ kiểm duyệt",
                        status="pending_review",
                        created_by=user_map["lecturer@tlu.edu.vn"].id,
                    )
                    db.add(calc_res)
                    db.flush()
                    x, y, w_b, h_b = eq_rec.bbox_json
                    db.add(
                        Hotspot(
                            book_id=book.id,
                            book_version_id=ver.id,
                            page_id=page_by_num[gpage].id,
                            pdf_page_index=gpage,
                            printed_page_number=eq_rec.printed_page_number,
                            anchor_text=eq_num or "Công thức tính toán",
                            x=max(0.0, x - 0.12),
                            y=y,
                            w=min(0.4, max(0.14, w_b + 0.12)),
                            h=max(0.03, h_b),
                            hotspot_type="formula",
                            resource_ids_json=[calc_res.id],
                            explanation=f"Mở công cụ giải thích & tính toán cho công thức {eq_num}",
                            source_ref=f"Chương {cnum}, {eq_num}",
                            status="pending_review",
                            created_by=user_map["lecturer@tlu.edu.vn"].id,
                        )
                    )

            # Review Questions (All 44 verbatim + 3-level hints)
            for rq_d in ch_ext["review_questions"]:
                gpage = rq_d.get("global_pdf_page") or ch.pdf_page_end
                ppage = rq_d.get("printed_page") or ch.printed_page_end
                l1, l2, l3 = build_three_level_hints(cnum, rq_d["question_text"], gpage, ppage)
                rq = ReviewQuestion(
                    book_version_id=ver.id,
                    chapter_id=ch.id,
                    order_in_chapter=rq_d["order_in_chapter"],
                    question_text=rq_d["question_text"],
                    pdf_page_index=gpage,
                    printed_page_number=ppage,
                    hints_level1=l1,
                    hints_level2=l2,
                    hints_level3=l3,
                    review_status="pending_review",
                )
                db.add(rq)
                db.flush()
                if rq_d.get("bbox") and gpage in page_by_num:
                    x, y, w_b, h_b = rq_d["bbox"]
                    db.add(
                        Hotspot(
                            book_id=book.id,
                            book_version_id=ver.id,
                            page_id=page_by_num[gpage].id,
                            pdf_page_index=gpage,
                            printed_page_number=ppage,
                            anchor_text=rq.question_text[:120],
                            x=x,
                            y=y,
                            w=min(0.7, max(0.2, w_b)),
                            h=max(0.025, h_b),
                            hotspot_type="review_question",
                            resource_ids_json=[],
                            explanation=f"Mở gợi ý 3 cấp độ & khung tự trả lời cho Câu hỏi #{rq.order_in_chapter} Chương {cnum} (không cung cấp đáp án hoàn chỉnh).",
                            source_ref=f"Chương {cnum}, Câu hỏi ôn tập #{rq.order_in_chapter}",
                            status="pending_review",
                            created_by=user_map["lecturer@tlu.edu.vn"].id,
                        )
                    )

            # Chapter 5 Case Study
            for cs_d in ch_ext["case_studies"]:
                gpage = cs_d.get("global_pdf_page") or ch.pdf_page_end
                ppage = cs_d.get("printed_page") or ch.printed_page_end
                cs = CaseStudy(
                    book_version_id=ver.id,
                    chapter_number=cnum,
                    title=cs_d["title"],
                    original_prompt=cs_d["raw_text"],
                    pdf_page_index=gpage,
                    printed_page_number=ppage,
                    site_parameters_json={
                        "building_stories": 12,
                        "excavation_depth_m": 5.0,
                        "excavation_width_m": 10.0,
                        "groundwater_depth_m": 2.5,
                        "adjacent_structures": "Nhà dân lân cận sát công trình",
                        "soil_condition": "Đất yếu và nước thấm nhiều",
                        "initial_contractor_plan": "Hàng cọc ván cừ thép (gặp khó khăn thi công do đất yếu và thấm)",
                    },
                    options_catalog_json=[
                        {
                            "id": "sheet_pile_plus_jet",
                            "name": "Cừ thép kết hợp cọc xi măng đất (Jet Grouting) chống thấm & hệ chống trong",
                            "pros": ["Khắc phục rò rỉ nước qua khớp cừ", "Tận dụng được thiết bị hạ cừ nếu kiểm soát rung", "Tương tự kinh nghiệm hầm Kim Liên nêu tại Mục 5.2.2.1"],
                            "cons": ["Phải kiểm soát áp lực phụt gần móng nhà dân", "Hệ chống trong chiếm không gian đào"],
                            "urban_vibration_risk": "Trung bình – cần ép tĩnh cừ thay vì đóng búa",
                        },
                        {
                            "id": "secant_pile_wall",
                            "name": "Tường cọc khoan nhồi tiếp xúc / giao nhau (Secant pile) + Hệ chống thép H",
                            "pros": ["Không gây rung động mạnh ảnh hưởng nhà dân", "Chống thấm tốt hơn tường cọc thưa", "Phù hợp mặt bằng hẹp đô thị (Mục 5.2.4.3)"],
                            "cons": ["Giá thành cao hơn cừ thép đơn thuần", "Cần kiểm soát bùn thải bentonite"],
                            "urban_vibration_risk": "Thấp",
                        },
                        {
                            "id": "barrette_wall",
                            "name": "Tường trong đất (Barrette) kết hợp giằng chống / Top-Down",
                            "pros": ["Độ cứng rất cao, hạn chế chuyển vị nhà dân tối đa", "Kín nước tốt, có thể làm tường tầng hầm vĩnh cửu"],
                            "cons": ["Chi phí đầu tư cao nhất với hố sâu 5m", "Đòi hỏi mặt bằng đặt trạm bentonite và cẩu lớn"],
                            "urban_vibration_risk": "Rất thấp",
                        },
                        {
                            "id": "ground_anchor",
                            "name": "Tường chắn kết hợp neo trong đất (Ground Anchor)",
                            "pros": ["Giải phóng mặt bằng đào bên trong hố móng"],
                            "cons": ["NGUY CƠ PHÁP LÝ & KỸ THUẬT: Bầu neo lấn sang phạm vi nền móng nhà dân lân cận (Mục 5.2.3.2)"],
                            "urban_vibration_risk": "Thấp nhưng vướng ranh giới đất lân cận",
                        },
                    ],
                    missing_survey_items_json=[
                        "Báo cáo địa chất chi tiết các lớp đất (chiều dày tầng đất yếu, chỉ tiêu c, φ, γ, hệ số thấm k).",
                        "Thông số thủy văn: biên độ dao động mực nước ngầm, tầng chứa nước có áp hay không.",
                        "Khoảng cách thực tế từ mép hố đào tới móng nhà dân và hiện trạng kết cấu/nứt sẵn có của nhà lân cận.",
                        "Ranh giới cho phép thi công neo đất sang khu đất liền kề (nếu xét phương án neo).",
                        "Tính toán kiểm tra ổn định tổng thể, chuyển vị ngang tường vây và đẩy bục đáy hố móng.",
                    ],
                    safety_disclaimer=(
                        "KHUYẾN CÁO AN TOÀN KỸ THUẬT: Mô hình tương tác phục vụ phân tích phương án học tập. "
                        "Không thể khẳng định một phương án thi công là an toàn khi chưa có đầy đủ số liệu khảo sát địa chất – thủy văn, "
                        "hiện trạng công trình lân cận và tính toán kiểm định kỹ thuật chính thức."
                    ),
                )
                db.add(cs)

            # Anomalies (Author Review Flags)
            for an in ch_ext["anomalies"]:
                pos = f"P{an['paragraph_index']}" if "paragraph_index" in an else f"T{an.get('table_index', '')}"
                db.add(
                    AuthorReviewFlag(
                        book_version_id=ver.id,
                        chapter_number=cnum,
                        flag_type=an["type"],
                        location_ref=pos,
                        original_snippet=an["snippet"],
                        recommendation=an["recommendation"],
                        resolution_status="open",
                    )
                )

            # Chapter Concept Map
            cm_data = CHAPTER_MIND_MAPS.get(cnum)
            if cm_data:
                db.add(
                    ConceptMap(
                        book_version_id=ver.id,
                        chapter_id=ch.id,
                        title=cm_data["title"],
                        nodes_json=cm_data["nodes"],
                        edges_json=cm_data["edges"],
                        status="pending_review",
                    )
                )

        # Glossary terms (link first matching PDF page)
        all_pages = list(page_by_num.values())
        for term_vi, term_en, def_vi, simp, src_ref in GLOSSARY_TERMS:
            matched_pg = None
            t_norm = normalize_vi(term_vi.split("(")[0].strip())
            for pg in all_pages:
                if t_norm in pg.text_normalized:
                    matched_pg = pg.pdf_page_index
                    break
            db.add(
                GlossaryTerm(
                    book_id=book.id,
                    term_vi=term_vi,
                    term_en=term_en,
                    definition_vi=def_vi,
                    simple_explanation=simp,
                    source_ref=src_ref,
                    pdf_page_index=matched_pg,
                    status="pending_review",
                )
            )

        # Supplementary Practice Questions
        for pq in PRACTICE_QUESTIONS:
            db.add(
                PracticeQuestion(
                    book_id=book.id,
                    chapter_number=pq["ch"],
                    question_type=pq["type"],
                    prompt=pq["prompt"],
                    options_json=pq["options"],
                    correct_answer_json={"answer": pq["answer"]},
                    explanation=pq["exp"],
                    source_ref=pq["ref"],
                    is_ai_generated=True,
                    show_answer_in_practice=True,
                    status="pending_review",
                )
            )

        # Sample Classroom, Lesson Plan & Assignment
        cls = Classroom(code="64CTN1-CNXLNM", name="Lớp 64CTN1 – Công nghệ xử lý nền móng", course_id=course_fe.id, lecturer_id=user_map["lecturer@tlu.edu.vn"].id, semester="HK1-2026-2027")
        db.add(cls)
        db.flush()
        db.add(ClassMember(class_id=cls.id, user_id=user_map["student@tlu.edu.vn"].id))
        db.add(
            LessonPlan(
                title="Bài giảng Tuần 6: Công nghệ thi công Cọc khoan nhồi (Chương 4)",
                book_id=book.id,
                lecturer_id=user_map["lecturer@tlu.edu.vn"].id,
                items_json=[
                    {"item_type": "page", "title": "Mở đầu Cọc khoan nhồi (Mục 4.2.1)", "source_ref": "Chương 4, PDF tr. 188 (Tr. in 197)", "link_path": f"/books/{book.id}/read?page=188", "summary": "Phạm vi áp dụng đường kính 0,4–3,0 m, sâu tới 120 m tại cầu Mỹ Thuận, Cần Thơ.", "speaker_notes": "Nhấn mạnh ưu điểm không rung chấn ở đô thị và cầu lớn."},
                    {"item_type": "model_3d", "title": "Mô phỏng 3D Cọc khoan nhồi 8 giai đoạn", "source_ref": "Mục 4.2.6", "link_path": "/lab?sim=ch4-bored-pile-construction", "summary": "Trình chiếu từng bước hạ ống vách, khoan dưới bentonite, thổi rửa đáy, hạ lồng thép và đổ bê tông ống Tremie.", "speaker_notes": "Xoay mặt cắt 3D để sinh viên quan sát độ ngập ống Tremie 1–3 m."},
                    {"item_type": "exercise", "title": "Bài tập tình huống bảo vệ hố móng Chương 5", "source_ref": "Chương 5, PDF tr. 272 (Tr. in 281)", "link_path": "/learning?tab=case-study", "summary": "Thảo luận nhóm tại lớp về dữ kiện khảo sát còn thiếu và so sánh phương án chống đỡ.", "speaker_notes": "Không chốt phương án an toàn khi chưa có đủ số liệu địa chất."},
                ],
            )
        )
        db.add(
            Assignment(
                class_id=cls.id,
                title="Đọc Chương 4 & Hoàn thành thực hành trình tự Cọc khoan nhồi",
                assignment_type="reading",
                target_ref_json={"book_id": book.id, "chapter_number": 4, "pdf_page": 188},
                created_by=user_map["lecturer@tlu.edu.vn"].id,
            )
        )

        db.commit()
        print("Database seeded successfully for Book 1!")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
