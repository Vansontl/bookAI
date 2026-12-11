"""Stage 7 Universal Multi-Textbook Scalability Test: prove adding a 2nd textbook (non-geotech) works with zero core code changes."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR))

from services.api.app.main import app  # noqa: E402

client = TestClient(app)


def _get_admin_pw() -> str:
    val = os.environ.get("TEST_ADMIN_PASSWORD", "").strip()
    if val:
        return val
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith("TEST_ADMIN_PASSWORD="):
                return line.split("=", 1)[1].strip()
    pytest.skip("Set TEST_ADMIN_PASSWORD in .env or environment to run scalability test.")
    return ""


def _login_admin() -> str:
    r = client.post("/api/v1/auth/login", json={"email": "admin@tlu.edu.vn", "password": _get_admin_pw()})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def test_multibook_ingestion_publishing_and_shared_resource_reuse():
    token = _login_admin()
    headers = {"Authorization": f"Bearer {token}"}
    docx_path = ROOT_DIR / "source_documents" / "sample_construction_law" / "huong-dan-an-toan-phap-luat-thi-cong-C1.docx"
    assert docx_path.exists(), "Run scripts/create_sample_law_textbook.py first."

    slug = "phap-luat-an-toan-thi-cong"
    books_resp = client.get("/api/v1/books", headers=headers).json()
    existing = next((b for b in books_resp["items"] if b["slug"] == slug), None)

    if not existing:
        cr = client.post(
            "/api/v1/studio/books",
            headers=headers,
            json={
                "slug": slug,
                "title": "Hướng dẫn An toàn & Pháp luật Thi công Xây dựng",
                "subtitle": "Giáo trình thử nghiệm đa ngành — Phiên bản mẫu",
                "domain": "law",
                "language": "vi",
                "authors": ["Bộ môn Quản lý Xây dựng - TLU"],
                "description": "Giáo trình kiểm thử tính phổ quát đa lĩnh vực trên nền tảng TLU SmartBook Studio.",
                "access_scope": "public",
                "version_label": "v1.0",
            },
        )
        assert cr.status_code == 201, cr.text
        book_id = cr.json()["book_id"]
        ver_id = cr.json()["version_id"]

        with docx_path.open("rb") as f:
            ing = client.post(
                f"/api/v1/studio/books/{book_id}/ingest",
                headers=headers,
                files={"file": (docx_path.name, f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
                data={"chapter_number": "1", "chapter_title": "Quy định chung về An toàn và Pháp luật Thi công"},
            )
        assert ing.status_code == 200, ing.text
        assert ing.json()["total_pdf_pages"] >= 1

        for next_st in ("pending_review", "approved", "published"):
            pub = client.post(
                "/api/v1/studio/reviews/transition",
                headers=headers,
                json={"target_type": "book_version", "target_id": ver_id, "to_status": next_st, "comment": "Stage 7 check"},
            )
            assert pub.status_code == 200, pub.text
    else:
        book_id = existing["id"]
        ver_id = existing["current_version"]["id"]

    # Share an existing cross-textbook resource onto Book #2 (linked_books_count >= 2)
    res_list = client.get("/api/v1/resources").json()["items"]
    assert len(res_list) > 0
    shared_res = res_list[0]
    lk = client.post(
        f"/api/v1/resources/{shared_res['id']}/link",
        headers=headers,
        json={"book_version_id": ver_id, "pdf_page_index": 1, "note": "Cross-book linked resource"},
    )
    assert lk.status_code in (200, 201), lk.text

    # Confirm Book 1 and Book 2 both serve cleanly via generic platform routes (authenticated)
    all_books = client.get("/api/v1/books", headers=headers).json()["items"]
    assert len(all_books) >= 2
    s_law = client.get(f"/api/v1/books/{book_id}/search", headers=headers, params={"q": "an toan"}).json()
    assert len(s_law["results"]) > 0
