"""Pre-generate and verify cached Vietnamese Neural TTS MP3 + SentenceBoundary JSON for textbook pages."""
from __future__ import annotations

import argparse
import asyncio
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from services.api.app.database import SessionLocal
from services.api.app.models import Book, BookVersion, Page
from services.api.app.tts_service import (
    get_page_audio_paths,
    normalize_text_for_tts,
    read_cached_audio_meta,
    synthesize_cached_audio,
)


async def pregenerate_pages(
    book_slug: str,
    voice_key: str,
    max_pages: int | None,
    page_list: list[int] | None,
    concurrency: int,
) -> dict[str, int]:
    db = SessionLocal()
    try:
        book = db.query(Book).filter(Book.slug == book_slug).first()
        if not book:
            raise SystemExit(f"Book not found: {book_slug}")
        ver = db.query(BookVersion).filter(BookVersion.book_id == book.id, BookVersion.is_current.is_(True)).first()
        if not ver:
            raise SystemExit(f"Current version not found for book: {book_slug}")
        q = db.query(Page).filter(Page.book_version_id == ver.id).order_by(Page.pdf_page_index)
        if page_list:
            q = q.filter(Page.pdf_page_index.in_(page_list))
        pages = q.all()
        if max_pages is not None:
            pages = pages[:max_pages]
        items = [(p.pdf_page_index, p.printed_page_number, p.text_content) for p in pages]
        ver_id = ver.id
    finally:
        db.close()

    sem = asyncio.Semaphore(max(1, concurrency))
    stats = {"cached": 0, "generated": 0, "failed": 0, "total": len(items)}

    async def process_one(pg_idx: int, printed_pg: int | None, raw_txt: str):
        mp3_path, meta_path = get_page_audio_paths(book_slug, ver_id, voice_key, pg_idx)
        for suffix in (".mp3.tmp", ".json.tmp"):
            stale = mp3_path.with_suffix(suffix)
            if stale.exists():
                stale.unlink(missing_ok=True)
        if read_cached_audio_meta(mp3_path, meta_path) is not None:
            stats["cached"] += 1
            return
        text = normalize_text_for_tts(raw_txt, printed_pg)
        async with sem:
            for attempt in range(3):
                try:
                    await synthesize_cached_audio(text, voice_key, mp3_path, meta_path)
                    stats["generated"] += 1
                    print(f"[OK] {book_slug} p.{pg_idx} ({voice_key})", flush=True)
                    return
                except Exception as exc:
                    if attempt == 2:
                        stats["failed"] += 1
                        print(f"[WARN] Failed page {pg_idx} ({voice_key}): {exc}", flush=True)
                    else:
                        await asyncio.sleep(1.0 * (attempt + 1))

    t0 = time.time()
    await asyncio.gather(*(process_one(pg, pn, txt) for pg, pn, txt in items))
    elapsed = round(time.time() - t0, 2)
    print(f"AUDIO_CACHE[{book_slug}][{voice_key}]: total={stats['total']} generated={stats['generated']} cached={stats['cached']} failed={stats['failed']} elapsed={elapsed}s", flush=True)
    return stats


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", default="cong-nghe-xu-ly-nen-mong")
    parser.add_argument("--voice", default="female", choices=["female", "male"])
    parser.add_argument("--max-pages", type=int, default=None)
    parser.add_argument("--pages", default="", help="Comma-separated PDF page numbers")
    parser.add_argument("--concurrency", type=int, default=3)
    args = parser.parse_args()
    page_list = [int(x.strip()) for x in args.pages.split(",") if x.strip()] if args.pages else None
    res = asyncio.run(pregenerate_pages(args.slug, args.voice, args.max_pages, page_list, args.concurrency))
    if res["failed"] > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
