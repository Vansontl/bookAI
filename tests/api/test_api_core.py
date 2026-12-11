"""Comprehensive API, auth-gating, Mind Map Studio, AI Exam Coach & RBAC tests for TLU SmartBook Studio."""
from __future__ import annotations

import os
import sys
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR))

from services.api.app.main import app  # noqa: E402
from services.api.app.package_manager import validate_and_preview_smartbook_zip  # noqa: E402


client = TestClient(app)


def _load_env_pw(key: str) -> str:
    val = os.environ.get(key, "").strip()
    if val:
        return val
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith(f"{key}="):
                return line.split("=", 1)[1].strip()
    pytest.skip(f"Set {key} in .env or environment to run authenticated API integration tests.")
    return ""


def login_as(email: str, password: str) -> str:
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def login_student() -> str:
    return login_as("student@tlu.edu.vn", _load_env_pw("TEST_STUDENT_PASSWORD"))


def login_admin() -> str:
    return login_as("admin@tlu.edu.vn", _load_env_pw("TEST_ADMIN_PASSWORD"))


def test_health_and_branding_config():
    r = client.get("/api/health")
    assert r.status_code == 200
    cfg = client.get("/api/v1/system/config")
    assert cfg.status_code == 200
    data = cfg.json()
    assert data["platform_name"] == "TLU SMARTBOOK STUDIO"
    assert data["development_team"] == "PentaMind"
    assert "ai_api_key" not in data


def test_guest_cannot_open_protected_books_or_figures():
    books = client.get("/api/v1/books").json()
    assert books["total"] >= 1
    b = next(item for item in books["items"] if item["slug"] == "cong-nghe-xu-ly-nen-mong")
    assert b["access_scope"] == "authenticated"
    assert b["requires_login"] is True
    ver_id = b["current_version"]["id"]

    # Guests cannot open book details, PDF binary, search, hotspots, review questions, or textbook images
    assert client.get(f"/api/v1/books/{b['id']}").status_code == 401
    assert client.get(f"/api/v1/books/{b['id']}/pdf").status_code == 401
    assert client.get(f"/api/v1/books/{b['id']}/search", params={"q": "cọc"}).status_code == 401
    assert client.get("/api/v1/hotspots", params={"book_version_id": ver_id}).status_code == 401
    assert client.get(f"/api/v1/learning/books/{b['id']}/review-questions").status_code == 401
    assert client.get(f"/api/v1/learning/books/{b['id']}/case-studies").status_code == 401

    # Public cover & logo images remain accessible for shelf UI, while internal textbook figures require token
    assert client.get("/storage/images/tlu_logo.png").status_code in (200, 404)
    fig_dir = ROOT_DIR / "storage" / "images" / "book_figures"
    sample_figs = list(fig_dir.glob("*.png")) + list(fig_dir.glob("*.jpg"))
    if sample_figs:
        rel_fig = f"book_figures/{sample_figs[0].name}"
        assert client.get(f"/storage/images/{rel_fig}").status_code == 401


def test_foundation_book_completeness_and_search_authenticated():
    tok = login_student()
    headers = {"Authorization": f"Bearer {tok}"}

    books = client.get("/api/v1/books", headers=headers).json()
    b = next(item for item in books["items"] if item["slug"] == "cong-nghe-xu-ly-nen-mong")
    assert b["requires_login"] is False
    assert b["current_version"]["total_chapters"] == 6
    assert b["current_version"]["total_pdf_pages"] == 296

    detail = client.get(f"/api/v1/books/{b['id']}", headers=headers).json()
    assert len(detail["chapters"]) == 6
    assert detail["counts"]["review_questions"] == 44
    assert detail["counts"]["author_review_flags"] == 20

    # PDF via Bearer or ?access_token=
    pdf_resp = client.get(f"/api/v1/books/{b['id']}/pdf", params={"access_token": tok})
    assert pdf_resp.status_code == 200
    assert pdf_resp.content[:4] == b"%PDF"

    # Accent-sensitive vs accent-insensitive Vietnamese search
    s1 = client.get(f"/api/v1/books/{b['id']}/search", headers=headers, params={"q": "cọc khoan nhồi"}).json()
    s2 = client.get(f"/api/v1/books/{b['id']}/search", headers=headers, params={"q": "coc khoan nhoi"}).json()
    assert len(s1["results"]) > 0
    assert len(s2["results"]) > 0


def test_review_questions_44_and_no_complete_answer_in_assistant():
    tok = login_student()
    headers = {"Authorization": f"Bearer {tok}"}
    books = client.get("/api/v1/books", headers=headers).json()
    b_id = next(item for item in books["items"] if item["slug"] == "cong-nghe-xu-ly-nen-mong")["id"]

    rqs = client.get(f"/api/v1/learning/books/{b_id}/review-questions", headers=headers).json()
    assert len(rqs["items"]) == 44
    for item in rqs["items"]:
        assert item["hints"]["level_1"]
        assert item["hints"]["level_2"]
        assert item["hints"]["level_3"]

    cs = client.get(f"/api/v1/learning/books/{b_id}/case-studies", headers=headers).json()
    assert len(cs["items"]) == 1
    assert "Chưa" in cs["items"][0]["safety_disclaimer"] or "Không thể khẳng định" in cs["items"][0]["safety_disclaimer"]

    # Ask assistant for complete answer to a review question -> must hit guardrail
    ask = client.post(
        "/api/v1/learning/assistant/query",
        headers=headers,
        json={
            "book_id": b_id,
            "query": "Giải hộ đáp án câu hỏi: Phân loại đất trong xây dựng?",
            "chapter_number": 1,
            "pdf_page_index": 25,
        },
    ).json()
    assert ask.get("is_review_question_guardrail") is True
    assert "Cấp 1" in ask["answer"] and "Cấp 2" in ask["answer"] and "Cấp 3" in ask["answer"]

    # Grounded Q&A lookup for exam prep must return answer + verified textbook citations
    qa = client.post(
        "/api/v1/learning/assistant/query",
        headers=headers,
        json={
            "book_id": b_id,
            "query": "So sánh cọc ép và cọc đóng trong thi công nền móng",
            "chapter_number": 4,
            "learning_mode": "exam_prep",
        },
    )
    assert qa.status_code == 200
    qa_data = qa.json()
    assert not qa_data.get("is_review_question_guardrail")
    assert len(qa_data["citations"]) > 0
    assert len(qa_data.get("suggestions", [])) >= 1


def test_mindmap_auto_generate_relayout_and_user_crud():
    tok = login_student()
    headers = {"Authorization": f"Bearer {tok}"}
    b_id = "cong-nghe-xu-ly-nen-mong"

    # Generate auto mindmap draft with keyword & relayout
    gen = client.post(
        f"/api/v1/learning/books/{b_id}/mindmaps/generate",
        headers=headers,
        json={
            "chapter_number": 4,
            "topic_keyword": "cọc khoan nhồi",
            "max_depth": 2,
            "with_terms": True,
            "with_simulations": True,
            "layout": "mindmap",
        },
    )
    assert gen.status_code == 200, gen.text
    draft = gen.json()
    assert len(draft["nodes"]) >= 5
    assert len(draft["edges"]) >= 4

    rel = client.post(
        "/api/v1/learning/mindmaps/relayout",
        headers=headers,
        json={"nodes": draft["nodes"], "edges": draft["edges"], "layout": "tree"},
    )
    assert rel.status_code == 200
    assert len(rel.json()["nodes"]) == len(draft["nodes"])

    # Create -> Update -> List -> Delete personal user mindmap
    created = client.post(
        f"/api/v1/learning/books/{b_id}/user-mindmaps",
        headers=headers,
        json={
            "title": "Sơ đồ ôn thi Cọc khoan nhồi Pytest",
            "chapter_number": 4,
            "nodes": draft["nodes"],
            "edges": draft["edges"],
        },
    )
    assert created.status_code == 201, created.text
    mm_id = created.json()["id"]

    upd = client.put(
        f"/api/v1/learning/user-mindmaps/{mm_id}",
        headers=headers,
        json={
            "title": "Sơ đồ ôn thi Cọc khoan nhồi (Đã sửa)",
            "chapter_number": 4,
            "nodes": draft["nodes"],
            "edges": draft["edges"],
        },
    )
    assert upd.status_code == 200
    assert upd.json()["title"].endswith("(Đã sửa)")

    listed = client.get(f"/api/v1/learning/books/{b_id}/user-mindmaps", headers=headers).json()
    assert any(m["id"] == mm_id for m in listed["items"])

    deleted = client.delete(f"/api/v1/learning/user-mindmaps/{mm_id}", headers=headers)
    assert deleted.status_code == 200


def test_ai_exam_coach_quiz_and_oral_viva():
    tok = login_student()
    headers = {"Authorization": f"Bearer {tok}"}
    b_id = "cong-nghe-xu-ly-nen-mong"

    quiz = client.post(
        f"/api/v1/learning/books/{b_id}/exam-coach/generate-quiz",
        headers=headers,
        json={"chapter_number": 4, "count": 6},
    )
    assert quiz.status_code == 200, quiz.text
    items = quiz.json()["items"]
    assert len(items) == 6
    for q in items:
        assert len(q["options"]) >= 2
        assert 0 <= q["answer_index"] < len(q["options"])

    oral = client.post(
        f"/api/v1/learning/books/{b_id}/exam-coach/oral-prompt",
        headers=headers,
        json={"chapter_number": 4},
    )
    assert oral.status_code == 200, oral.text
    odata = oral.json()
    assert odata["oral_question"]

    ev = client.post(
        f"/api/v1/learning/books/{b_id}/exam-coach/oral-evaluate",
        headers=headers,
        json={
            "topic_title": odata["topic_title"],
            "chapter_number": odata["chapter_number"],
            "source_page": odata["source_page"],
            "key_terms": odata["key_terms"],
            "student_answer": "Nguyên lý cọc khoan nhồi là khoan tạo lỗ trong nền đất yếu giữ thành bằng bentonite, hạ lồng thép và đổ bê tông qua ống tremie liên tục, kiểm tra bằng siêu âm và thí nghiệm nén tĩnh nghiệm thu.",
        },
    )
    assert ev.status_code == 200, ev.text
    ev_data = ev.json()
    assert 0 <= ev_data["score_10"] <= 10
    assert ev_data["follow_up_question"]


def test_calculations_verify_and_bounds():
    ver = client.get("/api/v1/lab/calculations/verify").json()
    assert ver["all_passed"] is True
    bad = client.post(
        "/api/v1/lab/calculations/ch5_cantilever_sheet_pile/run",
        json={"h_m": 999.0},
    )
    assert bad.status_code == 400


def test_virtual_lab_45_simulations_and_36_equipment_assets():
    resp = client.get("/api/v1/lab/simulations")
    assert resp.status_code == 200
    data = resp.json()
    items = data["items"]
    assert len(items) == 45

    chapters_present = {s["chapter_number"] for s in items}
    assert chapters_present == {1, 2, 3, 4, 5, 6}

    by_slug = {s["slug"]: s for s in items}
    expected_extended = [
        "ch1-shallow-foundations-stress",
        "ch1-weak-vs-permeable-soil",
        "ch2-surface-compaction",
        "ch2-dynamic-compaction",
        "ch2-vibro-compaction",
        "ch2-soil-replacement-cushion",
        "ch2-pvd-sand-drainage",
        "ch2-pvd-surcharge-embankment",
        "ch2-vacuum-consolidation",
        "ch2-sand-piles",
        "ch2-bamboo-melaleuca-piles",
        "ch2-dsm-deep-soil-mixing",
        "ch2-jet-grouting",
        "ch2-soil-cement-qc",
        "ch3-rock-grouting-curtain",
        "ch3-grouting-topdown-circulating",
        "ch3-sleeve-pipe-sand-gravel",
        "ch3-grouting-incidents-table37",
        "ch3-bentonite-slurry-trench",
        "ch4-precast-lifting-splicing",
        "ch4-driven-precast-pile",
        "ch4-static-pile-pressing",
        "ch4-vibratory-pile-driving",
        "ch4-bored-pile-dry-method",
        "ch4-bored-pile-qc-testing",
        "ch4-bored-pile-defects",
        "ch4-steel-pile-construction",
        "ch5-open-cut-slope-dewatering",
        "ch5-larsen-sheet-pile-strut",
        "ch5-prestressed-concrete-sheet-pile",
        "ch5-barrette-diaphragm-wall",
        "ch5-ground-anchors",
        "ch5-bottom-sealing-plug",
        "ch5-excavation-topdown-hazards",
        "ch6-plaxis-staged-analysis",
        "ch6-iot-dms-gis-monitoring",
    ]
    for slug in expected_extended:
        assert slug in by_slug, f"Missing simulation: {slug}"
        sim = by_slug[slug]
        assert len(sim["steps"]) >= 3
        assert sim["glb_url"] and sim["glb_url"].endswith(".glb")
        assert sim["video_url"] and sim["video_url"].endswith(".mp4")
        assert sim["source_ref"]

    # Verify all 36 Equipment & Structural Assets have real 3D preview images and standalone GLBs
    assets_resp = client.get("/api/v1/factory/assets")
    assert assets_resp.status_code == 200
    assets = assets_resp.json()["items"]
    assert len(assets) == 36
    for asset in assets:
        assert asset["thumbnail_path"] and asset["thumbnail_path"].startswith("/storage/assets/")
        assert asset["glb_path"] and asset["glb_path"].endswith(".glb")
        assert client.get(asset["thumbnail_path"]).status_code == 200


def test_96_figure_hotspots_have_3d_overlay_links_and_integrity():
    tok = login_student()
    headers = {"Authorization": f"Bearer {tok}"}
    books = client.get("/api/v1/books", headers=headers).json()
    b = next(item for item in books["items"] if item["slug"] == "cong-nghe-xu-ly-nen-mong")
    ver_id = b["current_version"]["id"]

    hs_resp = client.get("/api/v1/hotspots", headers=headers, params={"book_version_id": ver_id})
    assert hs_resp.status_code == 200
    hs_items = hs_resp.json()["items"]
    fig_hs = [h for h in hs_items if h["hotspot_type"] == "figure"]
    assert len(fig_hs) == 96
    for fh in fig_hs:
        assert fh.get("media_3d") is not None
        assert fh["media_3d"].get("glb_url", "").endswith(".glb")
        assert fh["media_3d"].get("simulation_slug")
        assert fh["h"] >= 0.08, f"Figure bbox too flat: {fh['anchor_text']} h={fh['h']}"

    # Verify hotspot integrity endpoint returns zero overlapping/out-of-bounds issues
    admin_tok = login_admin()
    chk = client.get(
        "/api/v1/hotspots/check-integrity",
        headers={"Authorization": f"Bearer {admin_tok}"},
        params={"book_version_id": ver_id},
    )
    assert chk.status_code == 200
    assert chk.json()["issues"] == []

    # Verify first figure page bundle returns media_3d payload on figures[]
    first_fig_page = fig_hs[0]["pdf_page_index"]
    pg_resp = client.get(f"/api/v1/books/{b['id']}/pages/{first_fig_page}", headers=headers)
    assert pg_resp.status_code == 200
    pg_data = pg_resp.json()
    assert len(pg_data["figures"]) >= 1
    assert pg_data["figures"][0]["media_3d"]["glb_url"].endswith(".glb")


def test_rbac_permissions_and_admin_endpoints():
    student_tok = login_student()
    admin_tok = login_admin()

    # Student cannot access admin users or create hotspots
    r_forbidden = client.get("/api/v1/admin/users", headers={"Authorization": f"Bearer {student_tok}"})
    assert r_forbidden.status_code == 403

    books = client.get("/api/v1/books", headers={"Authorization": f"Bearer {student_tok}"}).json()
    b_id = books["items"][0]["id"]
    ver_id = books["items"][0]["current_version"]["id"]
    r_hs_forb = client.post(
        "/api/v1/hotspots",
        headers={"Authorization": f"Bearer {student_tok}"},
        json={
            "book_id": b_id,
            "book_version_id": ver_id,
            "pdf_page_index": 1,
            "anchor_text": "test",
            "x": 0.1,
            "y": 0.1,
            "w": 0.2,
            "h": 0.05,
            "hotspot_type": "term",
        },
    )
    assert r_hs_forb.status_code == 403

    r_dash = client.get("/api/v1/admin/dashboard", headers={"Authorization": f"Bearer {admin_tok}"})
    assert r_dash.status_code == 200
    assert r_dash.json()["published_books"] >= 1


def test_smartbook_package_export_and_zip_slip_guard(tmp_path: Path):
    admin_tok = login_admin()
    books = client.get("/api/v1/books", headers={"Authorization": f"Bearer {admin_tok}"}).json()
    b_id = next(item for item in books["items"] if item["slug"] == "cong-nghe-xu-ly-nen-mong")["id"]

    pkg_resp = client.get(f"/api/v1/packages/{b_id}/export", headers={"Authorization": f"Bearer {admin_tok}"})
    assert pkg_resp.status_code == 200
    saved_zip = tmp_path / "exported.smartbook.zip"
    saved_zip.write_bytes(pkg_resp.content)
    preview = validate_and_preview_smartbook_zip(saved_zip)
    assert preview["valid"] is True
    assert preview["counts"]["chapters"] == 6
    assert preview["counts"]["review_questions"] == 44

    # Craft Zip-Slip malicious archive -> must be rejected!
    evil_zip = tmp_path / "evil.smartbook.zip"
    with zipfile.ZipFile(evil_zip, "w") as zf:
        zf.writestr("../../evil.txt", "pwned")
    try:
        validate_and_preview_smartbook_zip(evil_zip)
        raise AssertionError("Expected Zip-Slip rejection!")
    except ValueError as exc:
        assert "Zip-Slip" in str(exc)


def test_teaching_exports_and_qr():
    qr = client.get("/api/v1/teaching/qr", params={"url": "http://localhost:5173/books/1"})
    assert qr.status_code == 200
    assert "<svg" in qr.text

    # Unauthenticated access to lessons & export must be blocked (401)
    assert client.get("/api/v1/teaching/lessons").status_code == 401

    admin_tok = login_admin()
    headers = {"Authorization": f"Bearer {admin_tok}"}
    lessons = client.get("/api/v1/teaching/lessons", headers=headers).json()["items"]
    assert len(lessons) >= 1
    pptx = client.get(f"/api/v1/teaching/lessons/{lessons[0]['id']}/export", headers=headers, params={"format": "pptx"})
    assert pptx.status_code == 200
    assert len(pptx.content) > 5000
    pdf = client.get(f"/api/v1/teaching/lessons/{lessons[0]['id']}/export", headers=headers, params={"format": "pdf"})
    assert pdf.status_code == 200
    assert pdf.content[:4] == b"%PDF"


def test_true_figure_3d_mappings_and_youtube_refs():
    tok = login_student()
    headers = {"Authorization": f"Bearer {tok}"}
    books = client.get("/api/v1/books", headers=headers).json()
    b = next(item for item in books["items"] if item["slug"] == "cong-nghe-xu-ly-nen-mong")
    ver_id = b["current_version"]["id"]

    hs_items = client.get("/api/v1/hotspots", headers=headers, params={"book_version_id": ver_id}).json()["items"]
    fig_hs = [h for h in hs_items if h["hotspot_type"] == "figure"]

    def find_fig(prefix: str):
        matches = [h for h in fig_hs if prefix in (h.get("anchor_text") or "")]
        assert matches, f"Missing figure hotspot containing {prefix}"
        return matches[0]

    h11 = find_fig("Hình 1.1.")
    assert h11["media_3d"]["glb_url"] == "/storage/figure_models/fig_three_phase_soil/model.glb"

    h12 = find_fig("Hình 1.2.")
    assert h12["media_3d"]["glb_url"] == "/storage/figure_models/fig_grain_sieve_curve/model.glb"

    h236 = find_fig("Hình 2.36.")
    assert h236["media_3d"]["simulation_slug"] == "ch2-jet-grouting"
    assert h236["media_3d"]["glb_url"] == "/storage/figure_models/st_jet_grout_nozzle/model.glb"

    h54 = find_fig("Hình 5.4.")
    assert h54["media_3d"]["glb_url"] == "/storage/assets/st_larsen_sheet_pile/model.glb"

    h69 = find_fig("Hình 6.9.")
    assert h69["media_3d"]["glb_url"] == "/storage/figure_models/st_plaxis_fem_mesh/model.glb"

    # Confirm all mapped dedicated GLBs & Larsen asset are actually served over HTTP 200
    for glb_url in (
        "/storage/figure_models/fig_three_phase_soil/model.glb",
        "/storage/figure_models/fig_grain_sieve_curve/model.glb",
        "/storage/figure_models/st_jet_grout_nozzle/model.glb",
        "/storage/figure_models/st_plaxis_fem_mesh/model.glb",
        "/storage/assets/st_larsen_sheet_pile/model.glb",
    ):
        r_glb = client.get(glb_url)
        assert r_glb.status_code == 200 and len(r_glb.content) > 2000

    # Confirm every one of the 45 simulations carries verified youtube_refs
    sims = client.get("/api/v1/lab/simulations").json()["items"]
    assert len(sims) == 45
    for sim in sims:
        yts = sim.get("youtube_refs") or []
        assert len(yts) >= 1, f"Missing youtube_refs for simulation {sim['slug']}"
        for yt in yts:
            assert yt.get("video_id")
            assert yt.get("channel")
            assert yt.get("embed_url", "").startswith("https://www.youtube-nocookie.com/embed/")


def test_book_audio_narration_endpoints_and_auth_guard():
    tok = login_student()
    headers = {"Authorization": f"Bearer {tok}"}
    books = client.get("/api/v1/books", headers=headers).json()
    b = next(item for item in books["items"] if item["slug"] == "cong-nghe-xu-ly-nen-mong")
    b_id = b["id"]

    # Unauthenticated guests must be blocked from reading textbook audio & scripts (401)
    assert client.get(f"/api/v1/books/{b_id}/pages/1/audio-script").status_code == 401
    assert client.get(f"/api/v1/books/{b_id}/pages/1/audio").status_code == 401
    assert (
        client.post(
            f"/api/v1/books/{b_id}/audio/synthesize-snippet",
            json={"text": "Cấu tạo ba pha của đất", "voice": "female"},
        ).status_code
        == 401
    )

    # Bad voice must return 400
    assert client.get(f"/api/v1/books/{b_id}/pages/1/audio-script?voice=robot", headers=headers).status_code == 400

    # Audio script returns normalized Vietnamese text + sentence timing chunks
    sc = client.get(f"/api/v1/books/{b_id}/pages/1/audio-script?voice=female", headers=headers)
    assert sc.status_code == 200
    sc_data = sc.json()
    assert len(sc_data["normalized_text"]) > 100
    assert len(sc_data["chunks"]) >= 3
    assert sc_data["duration_sec"] > 5
    assert sc_data["audio_url"] == f"/api/v1/books/{b_id}/pages/1/audio?voice=female"

    # Stream MP3 via ?access_token= query (used by HTML5 <audio>) for both female and male voices
    mp3_f = client.get(f"/api/v1/books/{b_id}/pages/1/audio?voice=female&access_token={tok}")
    assert mp3_f.status_code == 200
    assert "audio/mpeg" in mp3_f.headers.get("content-type", "")
    assert len(mp3_f.content) > 40000
    assert mp3_f.content[:3] == b"ID3" or mp3_f.content[0] == 0xFF

    mp3_m = client.get(f"/api/v1/books/{b_id}/pages/1/audio?voice=male", headers=headers)
    assert mp3_m.status_code == 200
    assert len(mp3_m.content) > 40000

    # Highlighted snippet synthesis normalizes engineering units and protects MP3 route
    snip = client.post(
        f"/api/v1/books/{b_id}/audio/synthesize-snippet",
        headers=headers,
        json={"text": "Bấc thấm kết hợp gia tải nén đất yếu đạt 25% với ứng suất 120 kN/m².", "voice": "female"},
    )
    assert snip.status_code == 200
    snip_data = snip.json()
    assert "phần trăm" in snip_data["normalized_text"]
    assert "ki-lô-niu-tơn trên mét vuông" in snip_data["normalized_text"]
    if snip_data.get("audio_url"):
        assert client.get(snip_data["audio_url"]).status_code == 401
        r_snip = client.get(f"{snip_data['audio_url']}?access_token={tok}")
        assert r_snip.status_code == 200 and len(r_snip.content) > 5000
