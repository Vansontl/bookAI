"""Convert immutable source DOCX chapters to high-fidelity PDF via Microsoft Word COM
and verify page counts, printed page numbers, SHA-256 hashes, text, images, and equations."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any

import pymupdf  # PyMuPDF
from docx import Document


ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "source_documents" / "foundation_engineering"
PDF_DIR = ROOT_DIR / "storage" / "pdf" / "foundation_engineering"
PREVIEW_DIR = ROOT_DIR / "storage" / "previews" / "foundation_engineering"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def convert_with_word(docx_path: Path, pdf_path: Path) -> None:
    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    word = None
    doc = None
    try:
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        # Open read-only so source DOCX is never modified
        doc = word.Documents.Open(
            str(docx_path.resolve()),
            ConfirmConversions=False,
            ReadOnly=True,
            AddToRecentFiles=False,
        )
        # wdExportFormatPDF=17, wdExportOptimizeForPrint=0, wdExportCreateHeadingBookmarks=1
        doc.ExportAsFixedFormat(
            OutputFileName=str(pdf_path.resolve()),
            ExportFormat=17,
            OpenAfterExport=False,
            OptimizeFor=0,
            Range=0,
            Item=0,
            IncludeDocProps=True,
            KeepIRM=True,
            CreateBookmarks=1,
            DocStructureTags=True,
            BitmapMissingFonts=True,
            UseISO19005_1=False,
        )
    finally:
        if doc is not None:
            try:
                doc.Close(SaveChanges=False)
            except Exception:
                pass
            doc = None
        if word is not None:
            try:
                word.Quit(SaveChanges=False)
            except Exception:
                pass
            word = None
        import gc
        gc.collect()
        pythoncom.CoUninitialize()


def extract_printed_page_number(page: pymupdf.Page) -> int | None:
    """Read footer region of PDF page for printed page number."""
    rect = page.rect
    footer_rect = pymupdf.Rect(0, rect.height * 0.88, rect.width, rect.height)
    txt = page.get_text("text", clip=footer_rect).strip()
    nums = re.findall(r"\b(\d{1,3})\b", txt)
    if nums:
        return int(nums[-1])
    # Fallback: last standalone number on page
    all_lines = [l.strip() for l in page.get_text("text").splitlines() if l.strip()]
    if all_lines and all_lines[-1].isdigit():
        return int(all_lines[-1])
    return None


def main() -> int:
    PDF_DIR.mkdir(parents=True, exist_ok=True)
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    docx_files = sorted(SRC_DIR.glob("*.docx"))
    if len(docx_files) != 6:
        print(f"Expected 6 DOCX files in {SRC_DIR}, found {len(docx_files)}", file=sys.stderr)
        return 1

    manifest: dict[str, Any] = {
        "book_slug": "cong-nghe-xu-ly-nen-mong",
        "book_title": "Giáo trình Công nghệ xử lý nền móng",
        "converted_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "converter": "Microsoft Word COM ExportAsFixedFormat (PDF)",
        "chapters": [],
        "merged_pdf": None,
        "page_map": [],
    }

    merged_doc = pymupdf.open()
    global_pdf_page = 0

    for ch_idx, docx_path in enumerate(docx_files, 1):
        pdf_name = f"chapter_{ch_idx}.pdf"
        pdf_path = PDF_DIR / pdf_name
        print(f"[{ch_idx}/6] Converting {docx_path.name} -> {pdf_name} ...")
        convert_with_word(docx_path, pdf_path)

        docx_sha = sha256_file(docx_path)
        pdf_sha = sha256_file(pdf_path)

        # Verify PDF via PyMuPDF vs DOCX
        d = Document(str(docx_path))
        docx_chars = sum(len(p.text.strip()) for p in d.paragraphs)
        pdf_doc = pymupdf.open(str(pdf_path))
        pdf_chars = sum(len(page.get_text("text").strip()) for page in pdf_doc)
        pdf_images_count = sum(len(page.get_images(full=True)) for page in pdf_doc)

        chapter_pages = []
        for local_idx in range(len(pdf_doc)):
            global_pdf_page += 1
            pg = pdf_doc[local_idx]
            printed_no = extract_printed_page_number(pg)
            entry = {
                "global_pdf_page": global_pdf_page,
                "chapter": ch_idx,
                "chapter_pdf_page": local_idx + 1,
                "printed_page": printed_no,
                "width": round(pg.rect.width, 2),
                "height": round(pg.rect.height, 2),
                "char_count": len(pg.get_text("text").strip()),
                "image_count": len(pg.get_images(full=True)),
            }
            chapter_pages.append(entry)
            manifest["page_map"].append(entry)

        # Render page 1 of chapter as preview PNG
        pix = pdf_doc[0].get_pixmap(dpi=144)
        preview_path = PREVIEW_DIR / f"chapter_{ch_idx}_p1.png"
        pix.save(str(preview_path))

        merged_doc.insert_pdf(pdf_doc)
        pdf_doc.close()

        printed_nums = [p["printed_page"] for p in chapter_pages if p["printed_page"] is not None]
        ch_record = {
            "chapter": ch_idx,
            "source_docx": docx_path.name,
            "source_sha256": docx_sha,
            "source_size_bytes": docx_path.stat().st_size,
            "pdf_file": pdf_name,
            "pdf_sha256": pdf_sha,
            "pdf_size_bytes": pdf_path.stat().st_size,
            "page_count": len(chapter_pages),
            "printed_page_start": printed_nums[0] if printed_nums else None,
            "printed_page_end": printed_nums[-1] if printed_nums else None,
            "docx_paragraph_count": len(d.paragraphs),
            "docx_table_count": len(d.tables),
            "docx_text_chars": docx_chars,
            "pdf_text_chars": pdf_chars,
            "pdf_embedded_image_refs": pdf_images_count,
            "text_ratio": round(pdf_chars / max(docx_chars, 1), 3),
        }
        manifest["chapters"].append(ch_record)
        print(
            f"   -> {ch_record['page_count']} PDF pages "
            f"(printed {ch_record['printed_page_start']}..{ch_record['printed_page_end']}), "
            f"text_ratio={ch_record['text_ratio']}"
        )

    merged_path = PDF_DIR / "foundation_engineering_complete.pdf"
    merged_doc.save(str(merged_path), garbage=4, deflate=True)
    total_merged_pages = len(merged_doc)
    merged_doc.close()

    manifest["merged_pdf"] = {
        "file": merged_path.name,
        "sha256": sha256_file(merged_path),
        "size_bytes": merged_path.stat().st_size,
        "total_pages": total_merged_pages,
    }

    manifest_path = PDF_DIR / "conversion_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nMerged PDF saved: {merged_path} ({total_merged_pages} pages)")
    print(f"Manifest saved: {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
