"""Stage 6 V3 Smart Classroom Engine, LessonScript Timeline & Simulation Manifest Tests."""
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


def test_classroom_seeded_lessons_across_all_6_chapters_and_rbac():
    # Guest blocked on protected default book's classroom lessons
    assert client.get("/api/v1/classroom/lessons", params={"book_id": "cong-nghe-xu-ly-nen-mong"}).status_code == 401

    st_hdr = _tok("student@tlu.edu.vn", "TEST_STUDENT_PASSWORD")
    adm_hdr = _tok("admin@tlu.edu.vn", "TEST_ADMIN_PASSWORD")

    r_list = client.get("/api/v1/classroom/lessons", headers=st_hdr, params={"book_id": "cong-nghe-xu-ly-nen-mong"})
    assert r_list.status_code == 200, r_list.text
    items = r_list.json()["items"]
    assert len(items) >= 18
    chapters_covered = {it["chapter_number"] for it in items if it.get("chapter_number")}
    assert chapters_covered == {1, 2, 3, 4, 5, 6}

    # Check Flagship Ch.4 lesson timeline synchronization events & book excerpts
    r_ch4 = client.get("/api/v1/classroom/lessons/ch4-coc-khoan-nhoi-v3", headers=st_hdr)
    assert r_ch4.status_code == 200, r_ch4.text
    ch4 = r_ch4.json()
    assert len(ch4["segments"]) >= 6
    assert any(s.get("book_excerpt") for s in ch4["segments"])
    assert any(ev["event_type"] == "SET_SIMULATION_STAGE" for ev in ch4["events"])
    assert any(ev["event_type"] == "HIGHLIGHT_TEXT" for ev in ch4["events"])
    assert any(ev["event_type"] == "ASK_QUESTION" for ev in ch4["events"])

    # Draft creation by admin must stay hidden from students and be cleaned up cleanly
    slug = f"draft-lesson-{os.getpid()}"
    r_cr = client.post(
        "/api/v1/classroom/lessons",
        headers=adm_hdr,
        json={
            "book_id": ch4["book_id"],
            "chapter_number": 4,
            "slug": slug,
            "title": "INTERNAL_UNPUBLISHED_LESSON",
            "segments": [
                {
                    "segment_index": 1,
                    "title": "Draft",
                    "narration_text": "Nội dung nháp chưa kiểm duyệt.",
                    "page_number": 184,
                }
            ],
        },
    )
    assert r_cr.status_code == 201, r_cr.text
    lid = r_cr.json()["id"]
    try:
        # Student cannot access unpublished lesson (403)
        assert client.get(f"/api/v1/classroom/lessons/{lid}", headers=st_hdr).status_code == 403
        # Educator CAN render single segment cleanly
        r_seg = client.post(
            f"/api/v1/classroom/lessons/{lid}/render-segment",
            headers=adm_hdr,
            json={"segment_id": r_cr.json()["segments"][0]["id"], "mode": "viseme"},
        )
        assert r_seg.status_code == 200 and r_seg.json()["mode"] == "viseme_bank"

        # Learner progress tracking
        r_prog = client.post(
            f"/api/v1/classroom/sessions/ch4-coc-khoan-nhoi-v3/progress",
            headers=st_hdr,
            json={"current_segment_index": 2, "current_time_sec": 30.0},
        )
        assert r_prog.status_code == 200 and r_prog.json()["saved"] is True

        # SimulationManifest table covers all 45 simulations
        r_mf = client.get("/api/v1/classroom/simulations/manifests", headers=adm_hdr)
        assert r_mf.status_code == 200 and r_mf.json()["total"] >= 45
    finally:
        from services.api.app.database import SessionLocal
        from services.api.app.models import SmartLesson
        with SessionLocal() as db:
            db.query(SmartLesson).filter(SmartLesson.id == lid).delete()
            db.commit()


def test_all_videos_on_disk_have_voice_audio_and_vtt():
    import json
    import shutil
    import subprocess

    videos_dir = ROOT_DIR / "storage" / "videos"
    mp4s = sorted(videos_dir.glob("*.mp4"))
    assert len(mp4s) >= 46
    ffprobe = shutil.which("ffprobe")
    for mp4 in mp4s:
        assert mp4.with_suffix(".vtt").is_file(), f"Missing .vtt for {mp4.name}"
        if ffprobe:
            out = subprocess.check_output(
                [ffprobe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=codec_name", "-of", "json", str(mp4)],
                text=True,
            )
            streams = json.loads(out).get("streams", [])
            assert len(streams) >= 1 and streams[0].get("codec_name") == "aac", f"Missing AAC voice track in {mp4.name}"
