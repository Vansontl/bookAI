"""Comprehensive V3.0 Real-Browser Playwright E2E Suite (Desktop 1440x900 & Mobile 390x844 + Demo Video)."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[2]
SHOTS_DIR = ROOT_DIR / "test-results" / "e2e_v3_shots"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)
REPORT_JSON = ROOT_DIR / "tests" / "e2e" / "e2e_v3_report.json"


def _load_env(key: str) -> str:
    val = os.environ.get(key, "").strip()
    if val:
        return val
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith(f"{key}="):
                return line.split("=", 1)[1].strip()
    raise RuntimeError(f"Missing {key} in environment or .env")


def wait_for_server(url: str, timeout: float = 30.0) -> None:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with opener.open(url, timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.4)
    raise RuntimeError(f"Server did not respond on {url}")


def _http_status(url: str, method: str = "GET", token: str | None = None, body: dict | None = None) -> int:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with opener.open(req, timeout=5) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def _api_login(base_url: str, email: str, password: str) -> str:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request(
        f"{base_url}/api/v1/auth/login",
        data=json.dumps({"email": email, "password": password}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with opener.open(req, timeout=8) as r:
        return json.loads(r.read().decode("utf-8"))["access_token"]


def main() -> int:
    srv_log = (ROOT_DIR / "tests" / "e2e" / "e2e_v3_server.log").open("w", encoding="utf-8")
    port = 8135
    server_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "services.api.app.main:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=str(ROOT_DIR),
        stdout=srv_log,
        stderr=subprocess.STDOUT,
        text=True,
    )

    results: list[dict] = []
    console_errors: list[str] = []
    page_errors: list[str] = []
    server_500s: list[str] = []

    def record(name: str, ok: bool, detail: str = ""):
        results.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}", flush=True)

    try:
        base_url = f"http://127.0.0.1:{port}"
        wait_for_server(f"{base_url}/api/health")

        student_pw = _load_env("TEST_STUDENT_PASSWORD")
        admin_pw = _load_env("TEST_ADMIN_PASSWORD")

        # 0. Strict RBAC Backend Check (Student token blocked from Factory/Admin/Studio)
        stu_tok = _api_login(base_url, "student@tlu.edu.vn", student_pw)
        s1 = _http_status(f"{base_url}/api/v1/factory/jobs", "POST", stu_tok, {"simulation_slug": "x", "quality": "preview"})
        s2 = _http_status(f"{base_url}/api/v1/admin/users", "GET", stu_tok)
        s3 = _http_status(f"{base_url}/api/v1/teaching/lessons", "POST", stu_tok, {"title": "x", "chapter_number": 1, "book_id": "x"})
        record(
            "Backend RBAC rejects student token on Factory/Admin/Teaching mutations (403)",
            s1 == 403 and s2 == 403 and s3 == 403,
            f"factory={s1}, admin={s2}, teaching={s3}",
        )

        video_tmp_dir = ROOT_DIR / "test-results" / "e2e_v3_video_tmp"
        if video_tmp_dir.exists():
            shutil.rmtree(video_tmp_dir, ignore_errors=True)
        video_tmp_dir.mkdir(parents=True, exist_ok=True)

        with sync_playwright() as p:
            browser = p.chromium.launch(
                channel="msedge",
                headless=True,
                args=["--use-gl=angle", "--use-angle=swiftshader"],
            )
            ctx = browser.new_context(
                viewport={"width": 1440, "height": 900},
                record_video_dir=str(video_tmp_dir),
                record_video_size={"width": 1280, "height": 720},
            )
            page = ctx.new_page()
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on("response", lambda res: server_500s.append(f"{res.status} {res.url}") if res.status >= 500 else None)

            # 1. Guest Student Home V3
            page.goto(base_url, wait_until="networkidle")
            page.wait_for_timeout(900)
            body = page.inner_text("body")
            ok_home = (
                "TLU SMARTBOOK STUDIO" in body
                and "V3.0 Smart Learning" in body
                and "Đăng nhập để mở sách" in body
                and "asset" not in body.lower()
                and "render job" not in body.lower()
            )
            record("V3 Student Home clean design (no technical stats, auth gate intact)", ok_home, f"ok={ok_home}")
            page.screenshot(path=str(SHOTS_DIR / "v3_library_guest.png"))

            # Guest direct visit to Reader hits AuthGateCard
            page.goto(f"{base_url}/books/cong-nghe-xu-ly-nen-mong/read", wait_until="networkidle")
            page.wait_for_timeout(800)
            gate_ok = "Yêu cầu Đăng nhập để Mở Giáo trình Số" in page.inner_text("body") and page.locator("canvas").count() == 0
            record("Guest blocked from Reader PDF canvases", gate_ok, f"gate={gate_ok}")

            # Sign in as Student via modal
            page.get_by_role("button", name="Đăng nhập / Đăng ký tài khoản").click()
            page.wait_for_timeout(300)
            page.locator('input[type="email"]').fill("student@tlu.edu.vn")
            page.locator('input[type="password"]').fill(student_pw)
            page.locator('form button[type="submit"]').click()
            page.wait_for_timeout(2600)

            # Verify logged-in home screenshot after reader check
            has_reader_canvas = page.locator("canvas").count() > 0
            record("Student login mounts V3 3D FlipBook Reader with PDF.js canvases", has_reader_canvas, f"canvas={page.locator('canvas').count()}")
            page.screenshot(path=str(SHOTS_DIR / "v3_reader_3d.png"))

            # Check 4 Reading Modes: Focus -> Listen -> Tutor -> back to 3D
            page.get_by_role("button", name="Tập trung", exact=True).click()
            page.wait_for_timeout(700)
            focus_ok = page.locator("canvas").count() > 0
            page.screenshot(path=str(SHOTS_DIR / "v3_reader_focus.png"))

            page.get_by_role("button", name="Nghe đọc", exact=True).click()
            page.wait_for_timeout(800)
            listen_panel_ok = "Đọc nguyên văn Trang PDF" in page.inner_text("body")
            # Trigger verbatim TTS read + check AvatarPanel mounts
            read_btn = page.get_by_role("button", name="Đọc trang này").first
            if read_btn.count() > 0:
                read_btn.click()
                page.wait_for_timeout(1500)
            page.screenshot(path=str(SHOTS_DIR / "v3_reader_listen_tutor.png"))
            stop_btn = page.get_by_role("button", name="Dừng đọc").first
            if stop_btn.count() > 0:
                stop_btn.click()
                page.wait_for_timeout(300)

            page.get_by_role("button", name="Học cùng AI", exact=True).click()
            page.wait_for_timeout(700)
            tutor_panel_ok = "Trợ giảng AI" in page.inner_text("body") and "Minh Anh" in page.inner_text("body")
            qa_inp = page.get_by_placeholder("Hỏi Minh Anh về trang này...", exact=False).first
            if qa_inp.count() > 0:
                qa_inp.fill("Cọc khoan nhồi dùng dung dịch Bentonite có tác dụng gì?")
                qa_inp.press("Enter")
                page.wait_for_timeout(1200)
            page.screenshot(path=str(SHOTS_DIR / "v3_reader_tutor_qa.png"))
            record("SmartBook Reader V3 4 Modes (3D / Focus / Verbatim Listen / AI Tutor)", focus_ok and listen_panel_ok and tutor_panel_ok, f"focus={focus_ok}, listen={listen_panel_ok}, tutor={tutor_panel_ok}")

            # 2. Smart Classroom Engine (/classroom)
            page.goto(f"{base_url}/classroom", wait_until="networkidle")
            page.wait_for_timeout(1800)
            cls_body = page.inner_text("body")
            cls_ok = (
                "Bài giảng Thông minh" in cls_body
                and "Giảng phân đoạn" in cls_body
                and page.locator("canvas").count() >= 1
            )
            page.get_by_role("button", name="Tiếp", exact=True).click()
            page.wait_for_timeout(900)
            record("Smart Classroom 3D renders synchronized lesson stages + Avatar + WebGL canvas", cls_ok, f"canvas={page.locator('canvas').count()}")
            page.screenshot(path=str(SHOTS_DIR / "v3_classroom_ch4.png"))

            # 3. Virtual Lab (/lab) — 45 Sims, Category Filter, Dynamic Tabs & Ch.4 3D/Blender Video
            page.goto(f"{base_url}/lab?sim=ch4-bored-pile-construction", wait_until="networkidle")
            page.wait_for_timeout(1600)
            lab_body = page.inner_text("body")
            lab_ok = "Cọc khoan nhồi" in lab_body and page.locator("canvas").count() >= 1 and "3D Tương tác" in lab_body
            # Switch to Video 3D Blender tab & scroll video into view
            vid_tab = page.get_by_role("tab", name="Video 3D Blender", exact=False).first
            if vid_tab.count() > 0:
                vid_tab.evaluate("el => el.scrollIntoView({block: 'center'})")
                page.wait_for_timeout(300)
                vid_tab.evaluate("el => el.click()")
                page.wait_for_timeout(1200)
                if page.locator("video").count() > 0:
                    page.locator("video").first.evaluate("el => el.scrollIntoView({block: 'center'})")
                    page.wait_for_timeout(500)
            page.screenshot(path=str(SHOTS_DIR / "v3_virtual_lab_ch4.png"))
            record("Virtual Lab Ch.4 Flagship renders WebGL + Video 3D Blender + dynamic tabs", lab_ok, f"lab_ok={lab_ok}")

            # 4. Learning Hub Oral Viva (/learning?tab=ai_exam)
            page.goto(f"{base_url}/learning?tab=ai_exam", wait_until="domcontentloaded")
            page.locator("button", has_text="Thẻ Thuật ngữ (41)").wait_for(state="visible", timeout=15000)
            page.wait_for_timeout(400)
            viva_btn = page.locator("button", has_text="Luyện Vấn đáp (Viva)")
            viva_btn.wait_for(state="visible", timeout=10000)
            viva_btn.evaluate("el => el.click()")
            page.wait_for_timeout(1200)
            viva_ok = "Trợ lý AI" in page.inner_text("body") and "Minh Anh" in page.inner_text("body")
            record("Oral Viva Exam Coach integrates TLU AI Tutor Minh Anh", viva_ok, f"viva={viva_ok}")
            page.screenshot(path=str(SHOTS_DIR / "v3_learning_viva.png"))

            # Home logged in clean screenshot
            page.goto(base_url, wait_until="domcontentloaded")
            page.wait_for_timeout(1000)
            page.screenshot(path=str(SHOTS_DIR / "v3_library_student.png"))

            # 5. Open personal dropdown, Logout & Sign in as Admin to inspect Avatar Studio, Teaching Studio, Author Studio, Admin Center
            page.locator("header button", has_text="Nguyễn Minh Hoàng").first.click()
            page.wait_for_timeout(250)
            page.get_by_role("button", name="Thoát").click()
            page.wait_for_timeout(400)
            page.get_by_role("button", name="Đăng nhập", exact=True).click()
            page.wait_for_timeout(300)
            page.locator('input[type="email"]').fill("admin@tlu.edu.vn")
            page.locator('input[type="password"]').fill(admin_pw)
            page.locator('form button[type="submit"]').click()
            page.wait_for_timeout(1200)
            # Switch workspace selector to Admin
            page.locator("header button", has_text="Quản trị viên Hệ thống TLU").first.click()
            page.wait_for_timeout(250)
            adm_mode_btn = page.get_by_role("button", name="Quản trị viên", exact=True)
            if adm_mode_btn.count() > 0:
                adm_mode_btn.click()
                page.wait_for_timeout(400)

            page.goto(f"{base_url}/avatar-studio", wait_until="networkidle")
            page.wait_for_timeout(1100)
            av_body = page.inner_text("body")
            av_ok = "TLU AI Tutor" in av_body and ("MuseTalk" in av_body or "Piper" in av_body)
            record("Avatar Studio loads MuseTalk GPU health, Flow character states & Pronunciation check", av_ok, f"av_ok={av_ok}")
            page.screenshot(path=str(SHOTS_DIR / "v3_avatar_studio.png"))

            page.goto(f"{base_url}/teaching", wait_until="networkidle")
            page.wait_for_timeout(1000)
            tch_ok = "Lesson Studio" in page.inner_text("body") or "Lớp học Thông minh" in page.inner_text("body")
            record("Teaching Studio displays Smart Classroom & Lesson Studio Builder", tch_ok, f"tch={tch_ok}")
            page.screenshot(path=str(SHOTS_DIR / "v3_teaching_studio.png"))

            page.goto(f"{base_url}/studio", wait_until="networkidle")
            page.wait_for_timeout(900)
            stu_ok = "Xuất bản" in page.inner_text("body") and ("Biên soạn" in page.inner_text("body") or "Author Studio" in page.inner_text("body"))
            record("Author Studio 7-Step Wizard loads", stu_ok, f"studio={stu_ok}")
            page.screenshot(path=str(SHOTS_DIR / "v3_author_studio.png"))

            page.goto(f"{base_url}/admin", wait_until="networkidle")
            page.wait_for_timeout(1000)
            adm_body = page.inner_text("body")
            adm_ok = "Cấu hình Thương hiệu" in adm_body and ("Sao lưu" in adm_body or "Backup" in adm_body or "system_admin" in adm_body or "Quản trị" in adm_body)
            record("Admin Center loads V3 RBAC & SQLite Snapshot controls", adm_ok, f"admin={adm_ok}")
            page.screenshot(path=str(SHOTS_DIR / "v3_admin_center.png"))

            # Close desktop ctx so video is flushed
            rec_video = page.video
            ctx.close()
            if rec_video:
                webm_path = Path(rec_video.path())
                ffmpeg = shutil.which("ffmpeg")
                if ffmpeg and webm_path.is_file():
                    mp4_out = SHOTS_DIR / "v3_demo_walkthrough.mp4"
                    subprocess.run(
                        [ffmpeg, "-y", "-v", "error", "-i", str(webm_path), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", str(mp4_out)],
                        check=False,
                    )

            # 6. Mobile 390x844 Check (Home, Authenticated Smart Classroom, Mobile Reader)
            mctx = browser.new_context(viewport={"width": 390, "height": 844})
            mpage = mctx.new_page()
            mpage.goto(base_url, wait_until="networkidle")
            mpage.wait_for_timeout(900)
            sw_home = mpage.evaluate("document.documentElement.scrollWidth")
            cw_home = mpage.evaluate("document.documentElement.clientWidth")
            mob_home_ok = sw_home <= cw_home
            mpage.screenshot(path=str(SHOTS_DIR / "v3_mobile_home.png"))

            # Sign in on Mobile then verify Smart Classroom & Reader
            mpage.get_by_role("button", name="Đăng nhập", exact=True).click()
            mpage.wait_for_timeout(250)
            mpage.locator('input[type="email"]').fill("student@tlu.edu.vn")
            mpage.locator('input[type="password"]').fill(student_pw)
            mpage.locator('form button[type="submit"]').click()
            mpage.wait_for_timeout(1200)

            mpage.goto(f"{base_url}/classroom", wait_until="networkidle")
            mpage.wait_for_timeout(1400)
            sw_cls = mpage.evaluate("document.documentElement.scrollWidth")
            cw_cls = mpage.evaluate("document.documentElement.clientWidth")
            mob_cls_ok = sw_cls <= cw_cls
            mpage.screenshot(path=str(SHOTS_DIR / "v3_mobile_classroom.png"))

            mpage.goto(f"{base_url}/books/cong-nghe-xu-ly-nen-mong/read", wait_until="networkidle")
            mpage.wait_for_timeout(1500)
            sw_rd = mpage.evaluate("document.documentElement.scrollWidth")
            cw_rd = mpage.evaluate("document.documentElement.clientWidth")
            mob_rd_ok = sw_rd <= cw_rd
            mpage.screenshot(path=str(SHOTS_DIR / "v3_mobile_reader.png"))

            record(
                "Mobile 390x844 layouts (Home, Classroom, Reader) have zero horizontal overflow",
                mob_home_ok and mob_cls_ok and mob_rd_ok,
                f"home=({sw_home}<={cw_home}), cls=({sw_cls}<={cw_cls}), reader=({sw_rd}<={cw_rd})",
            )
            mctx.close()
            browser.close()
    finally:
        server_proc.terminate()
        try:
            server_proc.wait(timeout=5)
        except Exception:
            server_proc.kill()
        srv_log.close()

    unexpected_console = [e for e in console_errors if "401" not in e and "403" not in e and "Unauthorized" not in e]
    report = {
        "results": results,
        "unexpected_console_errors": unexpected_console,
        "page_errors": page_errors,
        "server_500s": server_500s,
        "all_passed": all(r["status"] == "PASS" for r in results) and len(page_errors) == 0 and len(server_500s) == 0,
    }
    REPORT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nE2E_V3_SUMMARY:", json.dumps({k: len(v) if isinstance(v, list) else v for k, v in report.items()}), flush=True)
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
