"""V3.1 Security Remediation Test Suite:
- Cross-unit editor/reviewer isolation (no global editor bypass)
- Cross-course student isolation & fail-closed ensure_book_access
- Hotspot PATCH status block & strict review transition state machine
- Virtual Lab / Resource per-book & status enforcement
- Zero-trust /storage/* media gate + HTTP 206 Range streaming
- Versioned book_id/version_id/content_hash isolation + rollback
"""
from __future__ import annotations

import os
import shutil
import sys
import uuid
from pathlib import Path

from fastapi import HTTPException
from fastapi.testclient import TestClient
import pymupdf
import pytest

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT_DIR))

from services.api.app.auth import ensure_book_access, hash_password  # noqa: E402
from services.api.app.database import SessionLocal  # noqa: E402
from services.api.app.main import app  # noqa: E402
from services.api.app.models import (  # noqa: E402
    AcademicUnit,
    AvatarMediaCache,
    Book,
    BookVersion,
    ClassMember,
    Classroom,
    Course,
    CourseBook,
    Department,
    Hotspot,
    Organization,
    Resource,
    Role,
    RoleAssignment,
    Simulation,
    User,
)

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


def _login_hdr(email: str, password: str) -> dict[str, str]:
    r = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def _make_pdf_bytes(text: str) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), text, fontsize=14)
    raw = doc.tobytes()
    doc.close()
    return raw


def test_ensure_book_access_fail_closed_when_missing_context():
    with SessionLocal() as db:
        stu = db.query(User).filter(User.email == "student@tlu.edu.vn").first()
        assert stu is not None
        with pytest.raises(HTTPException) as exc:
            ensure_book_access("course", (stu, ["student"]), db=None, book_obj=None)
        assert exc.value.status_code == 403


def test_cross_unit_cross_course_media_gate_and_version_rollback():
    uid = uuid.uuid4().hex[:8]
    stu_a_hdr = _login_hdr("student@tlu.edu.vn", _load_pw("TEST_STUDENT_PASSWORD"))

    temp_pw = "V31_TestPass!99"
    storage_root = ROOT_DIR / "storage"
    temp_files: list[Path] = []
    temp_dirs: list[Path] = []
    created_ids: dict[str, list[str]] = {
        "unit": [],
        "dept": [],
        "course": [],
        "class": [],
        "user": [],
        "book": [],
        "res": [],
        "sim": [],
        "cache": [],
        "hs": [],
    }

    try:
        with SessionLocal() as db:
            org = db.query(Organization).filter(Organization.code == "TLU").first()
            unit_a = db.query(AcademicUnit).filter(AcademicUnit.code == "KCT").first()
            course_a = db.query(Course).filter(Course.course_code == "CTN301").first()
            book_a = db.query(Book).filter(Book.slug == "cong-nghe-xu-ly-nen-mong").first()
            book_a_ver = db.query(BookVersion).filter(BookVersion.book_id == book_a.id, BookVersion.is_current.is_(True)).first()
            stu_a = db.query(User).filter(User.email == "student@tlu.edu.vn").first()
            assert org and unit_a and course_a and book_a and book_a_ver and stu_a

            # Verify seeded lecturer/reviewer were migrated off global scope onto Unit KCT
            for seeded_email in ("lecturer@tlu.edu.vn", "reviewer@tlu.edu.vn"):
                su = db.query(User).filter(User.email == seeded_email).first()
                if su:
                    ras = db.query(RoleAssignment).filter(RoleAssignment.user_id == su.id).all()
                    assert ras and all(ra.scope_type == "academic_unit" and ra.scope_id == unit_a.id for ra in ras)

            # Create Unit B, Dept B, Course B, Class B
            unit_b = AcademicUnit(organization_id=org.id, code=f"UB_{uid}", name=f"Khoa Co khi Test {uid}")
            db.add(unit_b)
            db.flush()
            created_ids["unit"].append(unit_b.id)

            dept_b = Department(academic_unit_id=unit_b.id, code=f"DB_{uid}", name=f"Bo mon B {uid}")
            db.add(dept_b)
            db.flush()
            created_ids["dept"].append(dept_b.id)

            course_b = Course(department_id=dept_b.id, course_code=f"CB_{uid}", name="Mon hoc B")
            db.add(course_b)
            db.flush()
            created_ids["course"].append(course_b.id)

            # Scoped Unit A Lecturer + Reviewer, and Unit B Lecturer/Admin + Student B
            lec_a = User(email=f"lec_a_{uid}@tlu.edu.vn", password_hash=hash_password(temp_pw), full_name="Giang vien Unit A", is_active=True)
            rev_a = User(email=f"rev_a_{uid}@tlu.edu.vn", password_hash=hash_password(temp_pw), full_name="Kiem duyet Unit A", is_active=True)
            lec_b = User(email=f"lec_b_{uid}@tlu.edu.vn", password_hash=hash_password(temp_pw), full_name="Giang vien Unit B", is_active=True)
            stu_b = User(email=f"stu_b_{uid}@tlu.edu.vn", password_hash=hash_password(temp_pw), full_name="Sinh vien Course B", is_active=True)
            db.add_all([lec_a, rev_a, lec_b, stu_b])
            db.flush()
            created_ids["user"].extend([lec_a.id, rev_a.id, lec_b.id, stu_b.id])

            for rname in ("lecturer", "author", "editor"):
                r_obj = db.query(Role).filter(Role.name == rname).first()
                if r_obj:
                    db.add(RoleAssignment(user_id=lec_a.id, role_id=r_obj.id, scope_type="academic_unit", scope_id=unit_a.id))
            rev_role = db.query(Role).filter(Role.name == "reviewer").first()
            if rev_role:
                db.add(RoleAssignment(user_id=rev_a.id, role_id=rev_role.id, scope_type="academic_unit", scope_id=unit_a.id))
            for rname in ("lecturer", "unit_admin", "reviewer", "author"):
                r_obj = db.query(Role).filter(Role.name == rname).first()
                if r_obj:
                    db.add(RoleAssignment(user_id=lec_b.id, role_id=r_obj.id, scope_type="academic_unit", scope_id=unit_b.id))
            st_role = db.query(Role).filter(Role.name == "student").first()
            if st_role:
                db.add(RoleAssignment(user_id=stu_b.id, role_id=st_role.id, scope_type="global", scope_id="global"))

            cls_b = Classroom(code=f"CLB_{uid}", name="Lop B", course_id=course_b.id, lecturer_id=lec_b.id, semester="HK1")
            db.add(cls_b)
            db.flush()
            created_ids["class"].append(cls_b.id)
            db.add(ClassMember(class_id=cls_b.id, user_id=stu_b.id))

            # Book B in Unit B with course-only scope bound to Course A (to test both Unit B isolation and Course A enrollment!)
            book_c_slug = f"test-course-book-{uid}"
            book_c = Book(
                slug=book_c_slug,
                title=f"Giao trinh Course A only {uid}",
                domain="foundation_engineering",
                organization_id=org.id,
                academic_unit_id=unit_a.id,
                access_scope="course",
                status="published",
            )
            db.add(book_c)
            db.flush()
            created_ids["book"].append(book_c.id)
            db.add(CourseBook(course_id=course_a.id, book_id=book_c.id))
            bv_c = BookVersion(book_id=book_c.id, version_label="v1.0", status="published", is_current=True)
            db.add(bv_c)
            db.flush()

            # Protected media files for Course A / Personal Avatar Cache
            sec_vid_rel = f"videos/sec_test_{uid}.mp4"
            sec_vid_file = storage_root / sec_vid_rel
            sec_vid_file.parent.mkdir(parents=True, exist_ok=True)
            sec_vid_file.write_bytes(b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom_TESTVIDEO")
            temp_files.append(sec_vid_file)

            sec_mod_dir = storage_root / "models" / f"sec_mod_{uid}"
            sec_mod_dir.mkdir(parents=True, exist_ok=True)
            (sec_mod_dir / "model.glb").write_bytes(b"glTF_RESTRICTED_TEST_MODEL")
            temp_dirs.append(sec_mod_dir)

            sec_fig_dir = storage_root / "figure_models" / f"sec_fig_{uid}"
            sec_fig_dir.mkdir(parents=True, exist_ok=True)
            (sec_fig_dir / "model.glb").write_bytes(b"glTF_COURSE_FIG_TEST_MODEL")
            temp_dirs.append(sec_fig_dir)

            av_cache_dir = storage_root / "avatar_cache"
            av_cache_dir.mkdir(parents=True, exist_ok=True)
            priv_cache_file = av_cache_dir / f"priv_{uid}.mp4"
            priv_cache_file.write_bytes(b"PRIVATE_TUTOR_MP4")
            temp_files.append(priv_cache_file)

            sim_course = Simulation(
                slug=f"sec-course-sim-{uid}",
                title=f"Course Protected Sim {uid}",
                book_id=book_c.id,
                chapter_number=1,
                glb_url=f"/storage/models/sec_mod_{uid}/model.glb",
                video_url=f"/storage/{sec_vid_rel}".replace("\\", "/"),
                access_scope="course",
                status="published",
            )
            sim_draft = Simulation(
                slug=f"sec-draft-sim-{uid}",
                title=f"Draft Sim {uid}",
                book_id=book_a.id,
                chapter_number=1,
                access_scope="authenticated",
                status="draft",
            )
            db.add_all([sim_course, sim_draft])
            db.flush()
            created_ids["sim"].extend([sim_course.id, sim_draft.id])

            res_course = Resource(
                slug=f"sec-course-res-{uid}",
                title=f"Protected Figure 3D {uid}",
                resource_type="figure",
                book_id=book_c.id,
                access_scope="course",
                media_url=f"/storage/figure_models/sec_fig_{uid}/model.glb",
                status="published",
            )
            res_draft = Resource(
                slug=f"sec-draft-res-{uid}",
                title=f"Draft Resource {uid}",
                resource_type="explanation",
                book_id=book_a.id,
                access_scope="authenticated",
                status="draft",
            )
            db.add_all([res_course, res_draft])
            db.flush()
            created_ids["res"].extend([res_course.id, res_draft.id])

            av_cache = AvatarMediaCache(
                cache_key=f"test_priv_{uid}",
                book_id=book_a.id,
                content_id=f"qa_{uid}",
                content_hash=f"sha256_{uid}",
                avatar_version_id="tlu_nu_sinh_v1",
                voice_id="piper_vi_female",
                is_personal=True,
                owner_user_id=stu_a.id,
                access_scope="restricted",
                video_url=f"/storage/avatar_cache/priv_{uid}.mp4",
            )
            db.add(av_cache)
            db.flush()
            created_ids["cache"].append(av_cache.id)

            book_a_id = book_a.id
            book_a_ver_id = book_a_ver.id
            book_c_id = book_c.id
            unit_b_id = unit_b.id
            res_course_id = res_course.id
            res_draft_id = res_draft.id
            sim_course_slug = sim_course.slug
            sim_draft_slug = sim_draft.slug
            lec_a_email = lec_a.email
            rev_a_email = rev_a.email
            lec_b_email = lec_b.email
            stu_b_email = stu_b.email
            db.commit()

        lec_a_hdr = _login_hdr(lec_a_email, temp_pw)
        rev_a_hdr = _login_hdr(rev_a_email, temp_pw)
        lec_b_hdr = _login_hdr(lec_b_email, temp_pw)
        stu_b_hdr = _login_hdr(stu_b_email, temp_pw)

        # 1. Cross-unit isolation: Lec B cannot edit Unit A book/hotspots/access
        cr_b = client.post(
            "/api/v1/studio/books",
            headers=lec_b_hdr,
            json={"slug": f"unit-b-book-{uid}", "title": f"Giao trinh Unit B {uid}", "academic_unit_id": unit_b_id, "access_scope": "authenticated"},
        )
        assert cr_b.status_code == 201, cr_b.text
        book_b_id = cr_b.json()["book_id"]
        ver_b_id = cr_b.json()["version_id"]
        created_ids["book"].append(book_b_id)

        # Lec A (Unit KCT) must NOT access Unit B book ingest or create book explicitly in Unit B
        r_cross_create = client.post(
            "/api/v1/studio/books",
            headers=lec_a_hdr,
            json={"slug": f"forbid-{uid}", "title": "Forbidden", "academic_unit_id": unit_b_id},
        )
        assert r_cross_create.status_code == 403

        r_cross_ing = client.post(
            f"/api/v1/studio/books/{book_b_id}/ingest",
            headers=lec_a_hdr,
            files={"file": ("ch1.pdf", _make_pdf_bytes("Unit B"), "application/pdf")},
            data={"chapter_number": "1", "chapter_title": "C1"},
        )
        assert r_cross_ing.status_code == 403

        # Lec B must NOT update Unit A book access via admin endpoint or create hotspots on Unit A book
        assert client.patch(f"/api/v1/admin/books/{book_a_id}/access", headers=lec_b_hdr, json={"access_scope": "public"}).status_code == 403
        assert client.post(
            "/api/v1/hotspots",
            headers=lec_b_hdr,
            json={
                "book_id": book_a_id,
                "book_version_id": book_a_ver_id,
                "pdf_page_index": 2,
                "anchor_text": "Cross unit attack",
                "x": 0.1, "y": 0.1, "w": 0.2, "h": 0.05,
                "hotspot_type": "note",
            },
        ).status_code == 403

        # 2. Hotspot PATCH status block + Review state machine enforcement (Unit A lecturer creates & reviewer publishes step-by-step)
        hs_cr = client.post(
            "/api/v1/hotspots",
            headers=lec_a_hdr,
            json={
                "book_id": book_a_id,
                "book_version_id": book_a_ver_id,
                "pdf_page_index": 2,
                "anchor_text": f"Valid Unit A Hotspot {uid}",
                "x": 0.12, "y": 0.12, "w": 0.2, "h": 0.06,
                "hotspot_type": "note",
                "explanation": "Thử nghiệm state machine",
            },
        )
        assert hs_cr.status_code == 201, hs_cr.text
        hs_id = hs_cr.json()["id"]
        created_ids["hs"].append(hs_id)

        # Cannot self-publish via PATCH /hotspots/{id}
        r_patch_pub = client.patch(f"/api/v1/hotspots/{hs_id}", headers=lec_a_hdr, json={"status": "published"})
        assert r_patch_pub.status_code == 422

        # Cross-unit Lec B cannot modify or transition Unit A hotspot
        assert client.patch(f"/api/v1/hotspots/{hs_id}", headers=lec_b_hdr, json={"anchor_text": "Hacked"}).status_code == 403
        assert client.post("/api/v1/studio/reviews/transition", headers=lec_b_hdr, json={"target_type": "hotspot", "target_id": hs_id, "to_status": "pending_review"}).status_code == 403

        # Direct draft -> published must be rejected (409)
        r_jump = client.post("/api/v1/studio/reviews/transition", headers=rev_a_hdr, json={"target_type": "hotspot", "target_id": hs_id, "to_status": "published"})
        assert r_jump.status_code == 409

        # Stepwise transition draft -> pending_review -> approved -> published succeeds
        for st in ("pending_review", "approved", "published"):
            r_tr = client.post("/api/v1/studio/reviews/transition", headers=rev_a_hdr, json={"target_type": "hotspot", "target_id": hs_id, "to_status": st})
            assert r_tr.status_code == 200, r_tr.text

        # 3. Cross-course student access (Student A in Course A vs Student B in Course B)
        assert client.get(f"/api/v1/books/{book_c_id}").status_code == 401
        assert client.get(f"/api/v1/books/{book_c_id}", headers=stu_b_hdr).status_code == 403
        assert client.get(f"/api/v1/books/{book_c_id}", headers=stu_a_hdr).status_code == 200

        # 4. Lab & Resource filtering + detail guards
        guest_res_ids = {r["id"] for r in client.get("/api/v1/resources").json()["items"]}
        assert res_course_id not in guest_res_ids
        assert res_draft_id not in guest_res_ids
        assert client.get(f"/api/v1/resources/{res_course_id}").status_code == 401
        assert client.get(f"/api/v1/resources/{res_course_id}", headers=stu_b_hdr).status_code == 403
        assert client.get(f"/api/v1/resources/{res_course_id}", headers=stu_a_hdr).status_code == 200

        guest_sim_slugs = {s["slug"] for s in client.get("/api/v1/lab/simulations").json()["items"]}
        assert sim_course_slug not in guest_sim_slugs
        assert sim_draft_slug not in guest_sim_slugs
        stu_b_sim_slugs = {s["slug"] for s in client.get("/api/v1/lab/simulations", headers=stu_b_hdr, params={"include_unpublished": True}).json()["items"]}
        assert sim_course_slug not in stu_b_sim_slugs
        assert sim_draft_slug not in stu_b_sim_slugs
        assert client.get(f"/api/v1/lab/simulations/{sim_course_slug}", headers=stu_b_hdr).status_code == 403
        assert client.get(f"/api/v1/lab/simulations/{sim_course_slug}", headers=stu_a_hdr).status_code == 200
        assert client.get(f"/api/v1/lab/simulations/{sim_draft_slug}", headers=stu_a_hdr).status_code == 403

        # 5. /storage/* zero-trust gate + Range 206 streaming
        assert client.get(f"/storage/videos/sec_test_{uid}.mp4").status_code == 401
        assert client.get(f"/storage/models/sec_mod_{uid}/model.glb").status_code == 401
        assert client.get(f"/storage/figure_models/sec_fig_{uid}/model.glb").status_code == 401
        assert client.get(f"/storage/avatar_cache/priv_{uid}.mp4").status_code == 401
        assert client.get("/storage/originals/anything.docx", headers=stu_a_hdr).status_code == 403
        assert client.get("/storage/pdf/anything.pdf", headers=stu_a_hdr).status_code == 403

        assert client.get(f"/storage/videos/sec_test_{uid}.mp4", headers=stu_b_hdr).status_code == 403
        assert client.get(f"/storage/models/sec_mod_{uid}/model.glb", headers=stu_b_hdr).status_code == 403
        assert client.get(f"/storage/figure_models/sec_fig_{uid}/model.glb", headers=stu_b_hdr).status_code == 403
        assert client.get(f"/storage/avatar_cache/priv_{uid}.mp4", headers=stu_b_hdr).status_code == 403

        r_vid_range = client.get(f"/storage/videos/sec_test_{uid}.mp4", headers={**stu_a_hdr, "Range": "bytes=0-15"})
        assert r_vid_range.status_code == 206
        assert len(r_vid_range.content) == 16
        assert client.get(f"/storage/models/sec_mod_{uid}/model.glb", headers=stu_a_hdr).status_code == 200
        assert client.get(f"/storage/figure_models/sec_fig_{uid}/model.glb", headers=stu_a_hdr).status_code == 200
        assert client.get(f"/storage/avatar_cache/priv_{uid}.mp4", headers=stu_a_hdr).status_code == 200

        # 6. Versioned immutable storage (book_id/version_id/content_hash) & Rollback
        ing1 = client.post(
            f"/api/v1/studio/books/{book_b_id}/ingest",
            headers=lec_b_hdr,
            files={"file": ("v1_doc.pdf", _make_pdf_bytes("Version 1 Content"), "application/pdf")},
            data={"chapter_number": "1", "chapter_title": "V1", "version_id": ver_b_id},
        )
        assert ing1.status_code == 200, ing1.text
        sha_v1 = ing1.json()["source_sha256"]
        for st in ("pending_review", "approved", "published"):
            assert client.post("/api/v1/studio/reviews/transition", headers=lec_b_hdr, json={"target_type": "book_version", "target_id": ver_b_id, "to_status": st}).status_code == 200

        nv2 = client.post(f"/api/v1/studio/books/{book_b_id}/versions", headers=lec_b_hdr, json={"version_label": "v2.0"})
        assert nv2.status_code == 201, nv2.text
        ver2_id = nv2.json()["version_id"]
        assert nv2.json()["is_current"] is False  # v1.0 stays live while v2.0 is draft!
        ing2 = client.post(
            f"/api/v1/studio/books/{book_b_id}/ingest",
            headers=lec_b_hdr,
            files={"file": ("v2_doc.pdf", _make_pdf_bytes("Version 2 Updated"), "application/pdf")},
            data={"chapter_number": "1", "chapter_title": "V2", "version_id": ver2_id},
        )
        assert ing2.status_code == 200, ing2.text
        sha_v2 = ing2.json()["source_sha256"]
        assert sha_v1 != sha_v2

        vers_list = client.get(f"/api/v1/studio/books/{book_b_id}/versions", headers=lec_b_hdr).json()["items"]
        v1_meta = next(v for v in vers_list if v["id"] == ver_b_id)
        v2_meta = next(v for v in vers_list if v["id"] == ver2_id)
        assert v1_meta["approved_pdf_path"] != v2_meta["approved_pdf_path"]
        assert Path(ROOT_DIR / v1_meta["approved_pdf_path"]).is_file()
        assert Path(ROOT_DIR / v2_meta["approved_pdf_path"]).is_file()
        temp_dirs.extend([ROOT_DIR / "storage" / "originals" / book_b_id, ROOT_DIR / "storage" / "pdf" / book_b_id, ROOT_DIR / "storage" / "images" / book_b_id])

        for st in ("pending_review", "approved", "published"):
            assert client.post("/api/v1/studio/reviews/transition", headers=lec_b_hdr, json={"target_type": "book_version", "target_id": ver2_id, "to_status": st}).status_code == 200
        # Rollback back to v1.0 cleanly without touching v2.0 files
        rb = client.post(f"/api/v1/studio/books/{book_b_id}/versions/{ver_b_id}/rollback", headers=lec_b_hdr)
        assert rb.status_code == 200, rb.text
        assert rb.json()["active_version_id"] == ver_b_id
        assert Path(ROOT_DIR / v1_meta["approved_pdf_path"]).is_file()
        assert Path(ROOT_DIR / v2_meta["approved_pdf_path"]).is_file()

        # Quick check list_books still doesn't leak Unit B books to Unit A editor when Unit B book is draft/restricted
        client.patch(f"/api/v1/admin/books/{book_b_id}/access", headers=lec_b_hdr, json={"access_scope": "restricted"})
        lec_a_books = {b["id"] for b in client.get("/api/v1/books", headers=lec_a_hdr).json()["items"]}
        assert book_b_id not in lec_a_books
    finally:
        for fp in temp_files:
            if fp.exists():
                fp.unlink()
        for dp in temp_dirs:
            if dp.exists():
                shutil.rmtree(dp, ignore_errors=True)
        with SessionLocal() as db:
            for hid in created_ids["hs"]:
                db.query(Hotspot).filter(Hotspot.id == hid).delete()
            for cid in created_ids["cache"]:
                db.query(AvatarMediaCache).filter(AvatarMediaCache.id == cid).delete()
            for sid in created_ids["sim"]:
                db.query(Simulation).filter(Simulation.id == sid).delete()
            for rid in created_ids["res"]:
                db.query(Resource).filter(Resource.id == rid).delete()
            for bid in created_ids["book"]:
                db.query(CourseBook).filter(CourseBook.book_id == bid).delete()
                db.query(Book).filter(Book.id == bid).delete()
            for clid in created_ids["class"]:
                db.query(ClassMember).filter(ClassMember.class_id == clid).delete()
                db.query(Classroom).filter(Classroom.id == clid).delete()
            for crid in created_ids["course"]:
                db.query(Course).filter(Course.id == crid).delete()
            for did in created_ids["dept"]:
                db.query(Department).filter(Department.id == did).delete()
            for uid_del in created_ids["unit"]:
                db.query(AcademicUnit).filter(AcademicUnit.id == uid_del).delete()
            for usrid in created_ids["user"]:
                db.query(RoleAssignment).filter(RoleAssignment.user_id == usrid).delete()
                db.query(User).filter(User.id == usrid).delete()
            db.commit()
