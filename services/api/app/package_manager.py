"""SmartBook Content Package (.smartbook.zip) Export and Safe Import Manager.

Protects against Zip-Slip path traversal, oversized archives (zip bombs), invalid
JSON schemas, and never executes scripts embedded inside imported packages.
"""
from __future__ import annotations

import hashlib
import json
import time
import zipfile
from pathlib import Path
from typing import Any

import jsonschema
from sqlalchemy.orm import Session

from .config import ROOT_DIR, settings
from .models import (
    Book,
    BookVersion,
    Chapter,
    ConceptMap,
    GlossaryTerm,
    Hotspot,
    Page,
    PracticeQuestion,
    Resource,
    ResourceLink,
    ReviewQuestion,
    Section,
    Simulation,
)


SCHEMA_PATH = ROOT_DIR / "packages" / "schemas" / "smartbook_manifest.schema.json"
MAX_UNCOMPRESSED_BYTES = 350 * 1024 * 1024  # 350 MB safety cap


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def export_smartbook_package(db: Session, book_id: str, out_dir: Path | None = None) -> Path:
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise ValueError(f"Không tìm thấy giáo trình {book_id}")
    version = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
    if not version:
        version = db.query(BookVersion).filter(BookVersion.book_id == book.id).first()
    if not version:
        raise ValueError(f"Giáo trình {book.title} chưa có phiên bản để đóng gói.")

    pkg_dir = out_dir or (settings.storage_path / "packages")
    pkg_dir.mkdir(parents=True, exist_ok=True)
    zip_path = pkg_dir / f"{book.slug}-{version.version_label}.smartbook.zip"

    chapters = db.query(Chapter).filter(Chapter.book_version_id == version.id).order_by(Chapter.chapter_number).all()
    ch_ids = [c.id for c in chapters]
    sections = db.query(Section).filter(Section.chapter_id.in_(ch_ids)).order_by(Section.sort_order).all() if ch_ids else []
    pages = db.query(Page).filter(Page.book_version_id == version.id).order_by(Page.pdf_page_index).all()
    hotspots = db.query(Hotspot).filter(Hotspot.book_version_id == version.id).all()
    res_links = db.query(ResourceLink).filter(ResourceLink.book_version_id == version.id).all()
    res_ids = list({rl.resource_id for rl in res_links})
    for h in hotspots:
        for rid in (h.resource_ids_json or []):
            if rid not in res_ids:
                res_ids.append(rid)
    resources = db.query(Resource).filter(Resource.id.in_(res_ids)).all() if res_ids else []
    glossary = db.query(GlossaryTerm).filter(GlossaryTerm.book_id == book.id).all()
    cmaps = db.query(ConceptMap).filter(ConceptMap.book_version_id == version.id).all()
    rqs = db.query(ReviewQuestion).filter(ReviewQuestion.book_version_id == version.id).order_by(ReviewQuestion.order_in_chapter).all()
    pqs = db.query(PracticeQuestion).filter(PracticeQuestion.book_id == book.id).all()
    sims = db.query(Simulation).filter(Simulation.book_id == book.id).all()

    file_hashes: dict[str, str] = {}
    pdf_arc_name = f"book/{book.slug}.pdf"
    pdf_sha = version.approved_pdf_sha256 or ""

    manifest: dict[str, Any] = {
        "package_format_version": "2.0.0",
        "exported_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "book": {
            "id": book.id,
            "slug": book.slug,
            "title": book.title,
            "subtitle": book.subtitle,
            "domain": book.domain,
            "language": book.language,
            "authors": book.authors_json,
            "publisher_info": book.publisher_info_json,
            "license": book.license_type,
        },
        "version": {
            "id": version.id,
            "version_label": version.version_label,
            "status": version.status,
            "pdf_path": pdf_arc_name,
            "pdf_sha256": pdf_sha,
            "total_pdf_pages": version.total_pdf_pages,
        },
        "chapters": [
            {
                "id": c.id,
                "chapter_number": c.chapter_number,
                "title": c.title,
                "summary": c.summary,
                "pdf_page_start": c.pdf_page_start,
                "pdf_page_end": c.pdf_page_end,
                "printed_page_start": c.printed_page_start,
                "printed_page_end": c.printed_page_end,
            }
            for c in chapters
        ],
        "sections": [
            {
                "id": s.id,
                "chapter_id": s.chapter_id,
                "code": s.code,
                "title": s.title,
                "level": s.level,
                "sort_order": s.sort_order,
                "pdf_page_index": s.pdf_page_index,
                "printed_page_number": s.printed_page_number,
            }
            for s in sections
        ],
        "pages": [
            {
                "id": p.id,
                "pdf_page_index": p.pdf_page_index,
                "printed_page_number": p.printed_page_number,
                "width_pt": p.width_pt,
                "height_pt": p.height_pt,
                "text_content": p.text_content,
            }
            for p in pages
        ],
        "hotspots": [
            {
                "id": h.id,
                "pdf_page_index": h.pdf_page_index,
                "printed_page_number": h.printed_page_number,
                "anchor_text": h.anchor_text,
                "x": h.x,
                "y": h.y,
                "w": h.w,
                "h": h.h,
                "hotspot_type": h.hotspot_type,
                "resource_ids": h.resource_ids_json,
                "explanation": h.explanation,
                "source_ref": h.source_ref,
                "status": h.status,
            }
            for h in hotspots
        ],
        "resources": [
            {
                "id": r.id,
                "slug": r.slug,
                "title": r.title,
                "resource_type": r.resource_type,
                "domain": r.domain,
                "description": r.description,
                "body": r.body_json,
                "media_url": r.media_url,
                "source_citation": r.source_citation,
                "license_info": r.license_info,
                "status": r.status,
            }
            for r in resources
        ],
        "glossary_terms": [
            {
                "id": g.id,
                "term_vi": g.term_vi,
                "term_en": g.term_en,
                "definition_vi": g.definition_vi,
                "simple_explanation": g.simple_explanation,
                "pdf_page_index": g.pdf_page_index,
                "source_ref": g.source_ref,
            }
            for g in glossary
        ],
        "concept_maps": [
            {
                "id": cm.id,
                "chapter_id": cm.chapter_id,
                "title": cm.title,
                "nodes": cm.nodes_json,
                "edges": cm.edges_json,
            }
            for cm in cmaps
        ],
        "simulations": [
            {
                "id": s.id,
                "slug": s.slug,
                "title": s.title,
                "chapter_number": s.chapter_number,
                "simulation_level": s.simulation_level,
                "level_badge": s.level_badge,
                "glb_url": s.glb_url,
                "video_url": s.video_url,
                "steps": s.steps_json,
            }
            for s in sims
        ],
        "review_questions": [
            {
                "id": rq.id,
                "chapter_id": rq.chapter_id,
                "order_in_chapter": rq.order_in_chapter,
                "question_text": rq.question_text,
                "pdf_page_index": rq.pdf_page_index,
                "printed_page_number": rq.printed_page_number,
            }
            for rq in rqs
        ],
        "question_hints": [
            {
                "question_id": rq.id,
                "level_1": rq.hints_level1,
                "level_2": rq.hints_level2,
                "level_3": rq.hints_level3,
            }
            for rq in rqs
        ],
        "practice_questions": [
            {
                "id": pq.id,
                "chapter_number": pq.chapter_number,
                "question_type": pq.question_type,
                "prompt": pq.prompt,
                "options": pq.options_json,
                "explanation": pq.explanation,
                "source_ref": pq.source_ref,
            }
            for pq in pqs
        ],
        "integrity": {"file_hashes": file_hashes},
    }

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        if version.approved_pdf_path:
            pdf_full = (ROOT_DIR / version.approved_pdf_path).resolve()
            if pdf_full.exists():
                raw_pdf = pdf_full.read_bytes()
                pdf_sha = _sha256_bytes(raw_pdf)
                manifest["version"]["pdf_sha256"] = pdf_sha
                file_hashes[pdf_arc_name] = pdf_sha
                zf.writestr(pdf_arc_name, raw_pdf)
        manifest["integrity"]["file_hashes"] = file_hashes
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.validate(instance=manifest, schema=schema)
        zf.writestr("manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8"))

    return zip_path


def validate_and_preview_smartbook_zip(zip_path: Path, extract_target: Path | None = None) -> dict[str, Any]:
    """Validate zip-slip safety, uncompressed budget, file hashes, and JSON Schema."""
    if not zipfile.is_zipfile(zip_path):
        raise ValueError("Tệp không phải định dạng .smartbook.zip hợp lệ.")

    with zipfile.ZipFile(zip_path, "r") as zf:
        infos = zf.infolist()
        total_uncompressed = sum(info.file_size for info in infos)
        if total_uncompressed > MAX_UNCOMPRESSED_BYTES:
            raise ValueError(f"Dung lượng giải nén vượt giới hạn an toàn ({MAX_UNCOMPRESSED_BYTES} bytes).")

        for info in infos:
            rel = Path(info.filename)
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError(f"Phát hiện đường dẫn nguy hiểm (Zip-Slip) trong gói: {info.filename}")
            if rel.suffix.lower() in {".py", ".sh", ".bat", ".ps1", ".exe", ".dll"}:
                raise ValueError(f"Từ chối gói chứa tệp thực thi không được phép: {info.filename}")

        if "manifest.json" not in zf.namelist():
            raise ValueError("Gói SmartBook thiếu manifest.json bắt buộc.")

        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.validate(instance=manifest, schema=schema)

        # Verify integrity hashes
        for arc_name, expected_sha in manifest["integrity"]["file_hashes"].items():
            if arc_name not in zf.namelist():
                raise ValueError(f"Thiếu tệp khai báo trong manifest: {arc_name}")
            actual_sha = _sha256_bytes(zf.read(arc_name))
            if actual_sha != expected_sha:
                raise ValueError(f"Sai mã kiểm tra SHA-256 cho tệp {arc_name}")

        if extract_target is not None:
            extract_target.mkdir(parents=True, exist_ok=True)
            resolved_root = extract_target.resolve()
            for info in infos:
                dest = (resolved_root / info.filename).resolve()
                if not dest.is_relative_to(resolved_root):
                    raise ValueError(f"Path traversal blocked: {info.filename}")
                if info.is_dir():
                    dest.mkdir(parents=True, exist_ok=True)
                else:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(zf.read(info.filename))

    return {
        "valid": True,
        "book": manifest["book"],
        "version": manifest["version"],
        "counts": {
            "chapters": len(manifest["chapters"]),
            "sections": len(manifest["sections"]),
            "pages": len(manifest["pages"]),
            "hotspots": len(manifest["hotspots"]),
            "resources": len(manifest["resources"]),
            "review_questions": len(manifest["review_questions"]),
            "practice_questions": len(manifest.get("practice_questions", [])),
        },
    }
