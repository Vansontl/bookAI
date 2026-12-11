"""Stage 1 V3 Security, RBAC, Draft Isolation, Immutability, PDF Unicode & Backup tests."""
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


def _load_pw(key: str) -> str:
    val = os.environ.get(key, "").strip()
    if val:
        return val
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith(f"{key}="):
                return line.split("=", 1)[1].strip()
    pytest.skip(f"Set {key} in .env or environment")
    return ""


def _tok(email: str, pw_key: str) -> dict[str, str]:
    r = client.post("/api/v1/auth/login", json={"email": email, "password": _load_pw(pw_key)})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_factory_and_teaching_require_educator_roles():
    st_hdr = _tok("student@tlu.edu.vn", "TEST_STUDENT_PASSWORD")
    # Guest -> 401
    assert client.get("/api/v1/factory/scenes").status_code == 401
    assert client.get("/api/v1/factory/jobs").status_code == 401
    assert client.get("/api/v1/teaching/lessons").status_code == 401
    # Student -> 403
    assert client.get("/api/v1/factory/scenes", headers=st_hdr).status_code == 403
    assert client.get("/api/v1/factory/jobs", headers=st_hdr).status_code == 403
    assert client.get("/api/v1/teaching/lessons", headers=st_hdr).status_code == 403
    # Admin -> 200
    adm_hdr = _tok("admin@tlu.edu.vn", "TEST_ADMIN_PASSWORD")
    assert client.get("/api/v1/factory/scenes", headers=adm_hdr).status_code == 200
    assert client.get("/api/v1/factory/jobs", headers=adm_hdr).status_code == 200


def test_draft_hotspots_hidden_from_students_and_published_immutable():
    adm_hdr = _tok("admin@tlu.edu.vn", "TEST_ADMIN_PASSWORD")
    st_hdr = _tok("student@tlu.edu.vn", "TEST_STUDENT_PASSWORD")
    books = client.get("/api/v1/books", headers=adm_hdr).json()["items"]
    main_book = next(b for b in books if b["slug"] == "cong-nghe-xu-ly-nen-mong")
    ver_id = main_book["current_version"]["id"]

    # Create a draft hotspot -> must NOT appear in student hotspots or page bundle
    cr = client.post(
        "/api/v1/hotspots",
        headers=adm_hdr,
        json={
            "book_id": main_book["id"],
            "book_version_id": ver_id,
            "pdf_page_index": 2,
            "anchor_text": "SECRET_UNPUBLISHED_DRAFT_HOTSPOT",
            "x": 0.1,
            "y": 0.1,
            "w": 0.2,
            "h": 0.05,
            "polygon": [[0.1, 0.1], [0.3, 0.1], [0.3, 0.15], [0.1, 0.15]],
            "hotspot_type": "note",
            "explanation": "Bản nháp nội bộ",
        },
    )
    assert cr.status_code == 201, cr.text
    hs_id = cr.json()["id"]
    try:
        st_hs = client.get("/api/v1/hotspots", headers=st_hdr, params={"book_version_id": ver_id, "include_drafts": True}).json()["items"]
        assert all(h["id"] != hs_id for h in st_hs)
        st_pg = client.get(f"/api/v1/books/{main_book['id']}/pages/2", headers=st_hdr, params={"include_draft_hotspots": True}).json()["hotspots"]
        assert all(h["id"] != hs_id for h in st_pg)
        # Admin CAN see drafts with include_drafts=True
        adm_hs = client.get("/api/v1/hotspots", headers=adm_hdr, params={"book_version_id": ver_id, "include_drafts": True}).json()["items"]
        assert any(h["id"] == hs_id and h["polygon"] is not None for h in adm_hs)
    finally:
        client.delete(f"/api/v1/hotspots/{hs_id}", headers=adm_hdr)

    # Published book version must reject mutating ingest with HTTP 409 Conflict
    r_mut = client.post(
        f"/api/v1/studio/books/{main_book['id']}/ingest",
        headers=adm_hdr,
        files={"file": ("dummy.pdf", b"%PDF-1.4\n", "application/pdf")},
        data={"chapter_number": "1", "chapter_title": "Test"},
    )
    assert r_mut.status_code == 409


def test_admin_sqlite_backup_endpoint():
    adm_hdr = _tok("admin@tlu.edu.vn", "TEST_ADMIN_PASSWORD")
    r_bk = client.post("/api/v1/admin/backup", headers=adm_hdr)
    assert r_bk.status_code == 200, r_bk.text
    fname = r_bk.json()["filename"]
    assert fname.endswith(".sqlite") and r_bk.json()["size_bytes"] > 10000
    r_lst = client.get("/api/v1/admin/backups", headers=adm_hdr)
    assert r_lst.status_code == 200
    assert any(item["filename"] == fname for item in r_lst.json()["items"])
