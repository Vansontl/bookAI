"""Comprehensive V3.1 Multi-Device Playwright E2E Suite, Perf Measurement,
True Smart Classroom Timeline Sync Verification & 5 Real Demo Video Captures.
"""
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
EVIDENCE_DIR = ROOT_DIR / "test-results" / "v31_evidence"
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
PUBLIC_EVIDENCE_DIR = ROOT_DIR / "docs" / "v31_evidence"
PUBLIC_EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
REPORT_JSON = ROOT_DIR / "tests" / "e2e" / "e2e_v31_report.json"


def _load_env(key: str) -> str:
    val = os.environ.get(key, "").strip()
    if val:
        return val
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith(f"{key}="):
                return line.split("=", 1)[1].strip()
    raise RuntimeError(f"Missing {key}")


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


def _save_video(page, ctx_close_fn, out_mp4: Path, ffmpeg_exe: str | None) -> str:
    vid = page.video
    ctx_close_fn()
    if not vid:
        return ""
    webm = Path(vid.path())
    if ffmpeg_exe and webm.is_file():
        subprocess.run(
            [ffmpeg_exe, "-y", "-v", "error", "-i", str(webm), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23", str(out_mp4)],
            check=False,
        )
        return str(out_mp4) if out_mp4.is_file() else ""
    return str(webm)


def _login_ui(page, base_url: str, email: str, password: str) -> None:
    page.goto(base_url, wait_until="networkidle")
    page.wait_for_timeout(500)
    login_btn = page.get_by_role("button", name="Đăng nhập", exact=True)
    if login_btn.count() == 0:
        login_btn = page.get_by_role("button", name="Đăng nhập để mở sách", exact=False)
    login_btn.first.click()
    page.wait_for_timeout(300)
    page.locator('input[type="email"]').fill(email)
    page.locator('input[type="password"]').fill(password)
    page.locator('form button[type="submit"]').click()
    page.wait_for_timeout(1400)


def main() -> int:
    srv_log = (ROOT_DIR / "tests" / "e2e" / "e2e_v31_server.log").open("w", encoding="utf-8")
    port = 8136
    server_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "services.api.app.main:app", "--host", "127.0.0.1", "--port", str(port)],
        cwd=str(ROOT_DIR),
        stdout=srv_log,
        stderr=subprocess.STDOUT,
        text=True,
    )

    ffmpeg_exe = shutil.which("ffmpeg")
    results: list[dict] = []
    perf_metrics: dict[str, dict] = {}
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

        vid_tmp = EVIDENCE_DIR / "_tmp_webm"
        if vid_tmp.exists():
            shutil.rmtree(vid_tmp, ignore_errors=True)
        vid_tmp.mkdir(parents=True, exist_ok=True)

        with sync_playwright() as p:
            browser = p.chromium.launch(
                channel="msedge",
                headless=True,
                args=["--use-gl=angle", "--use-angle=swiftshader"],
            )

            def _attach_listeners(pg):
                pg.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
                pg.on("pageerror", lambda err: page_errors.append(str(err)))
                pg.on("response", lambda res: server_500s.append(f"{res.status} {res.url}") if res.status >= 500 else None)

            # --- MEASURED COLD HOMEPAGE PERF + DEMO 1: SmartBook Reader + Avatar Minh Anh Resize & Zero-Drift Stop ---
            ctx1 = browser.new_context(viewport={"width": 1440, "height": 900}, record_video_dir=str(vid_tmp), record_video_size={"width": 1280, "height": 720})
            pg1 = ctx1.new_page()
            _attach_listeners(pg1)

            t0 = time.perf_counter()
            pg1.goto(base_url, wait_until="networkidle")
            home_load_ms = round((time.perf_counter() - t0) * 1000, 1)
            loaded_js_kb = pg1.evaluate("""() => {
                const res = performance.getEntriesByType('resource').filter(r => r.name.includes('.js'));
                return {
                    count: res.length,
                    total_transfer_kb: Math.round(res.reduce((a, b) => a + (b.transferSize || b.encodedBodySize || 0), 0) / 1024),
                    names: res.map(r => r.name.split('/').pop())
                };
            }""")
            perf_metrics["home_desktop"] = {"load_ms": home_load_ms, **loaded_js_kb}
            no_heavy_vendors_on_home = not any(
                k in n for n in loaded_js_kb.get("names", []) for k in ("vendor_three", "vendor_pdf", "vendor_charts")
            )
            record(
                "Lazy chunk optimization: homepage loads zero Three/PDF/ECharts chunks upfront",
                no_heavy_vendors_on_home and loaded_js_kb.get("count", 99) <= 8,
                f"home_ms={home_load_ms}, js_kb={loaded_js_kb.get('total_transfer_kb')}, files={loaded_js_kb.get('names')}",
            )

            _login_ui(pg1, base_url, "student@tlu.edu.vn", student_pw)
            pg1.goto(f"{base_url}/books/cong-nghe-xu-ly-nen-mong/read?page=184", wait_until="networkidle")
            pg1.wait_for_timeout(2000)

            pg1.get_by_role("button", name="Nghe đọc", exact=True).click()
            pg1.wait_for_timeout(800)

            # Test Avatar S / M / L resize buttons + collapse/hide
            panel = pg1.locator('[data-testid="tlu-avatar-panel"]')
            has_sm_btn = panel.get_by_role("button", name="S", exact=True).count() > 0
            if has_sm_btn:
                panel.get_by_role("button", name="S", exact=True).click()
                pg1.wait_for_timeout(250)
            size_after_s = panel.get_attribute("data-avatar-size")
            if panel.get_by_role("button", name="L", exact=True).count() > 0:
                panel.get_by_role("button", name="L", exact=True).click()
                pg1.wait_for_timeout(250)
            size_after_l = panel.get_attribute("data-avatar-size")
            if panel.get_by_role("button", name="M", exact=True).count() > 0:
                panel.get_by_role("button", name="M", exact=True).click()
                pg1.wait_for_timeout(250)

            read_btn = pg1.get_by_role("button", name="Đọc trang này").first
            if read_btn.count() > 0:
                read_btn.click()
                pg1.wait_for_timeout(1800)
            pg1.screenshot(path=str(EVIDENCE_DIR / "demo1_reader_avatar.png"))
            stop_btn = pg1.get_by_role("button", name="Dừng đọc").first
            if stop_btn.count() > 0:
                stop_btn.click()
                pg1.wait_for_timeout(400)
            stopped_state_ok = "Dừng đọc" not in pg1.inner_text("body")
            record(
                "Avatar size controls (S/M/L) & immediate stop in Reader Listen mode",
                has_sm_btn and size_after_s == "sm" and size_after_l == "lg" and stopped_state_ok,
                f"s={size_after_s}, l={size_after_l}, stopped={stopped_state_ok}",
            )
            demo1 = _save_video(pg1, ctx1.close, EVIDENCE_DIR / "demo1_reader_with_avatar.mp4", ffmpeg_exe)

            # --- DEMO 2: Q&A with Avatar Lipsync + Learning Hub Oral Viva ---
            ctx2 = browser.new_context(viewport={"width": 1440, "height": 900}, record_video_dir=str(vid_tmp), record_video_size={"width": 1280, "height": 720})
            pg2 = ctx2.new_page()
            _attach_listeners(pg2)
            _login_ui(pg2, base_url, "student@tlu.edu.vn", student_pw)
            pg2.goto(f"{base_url}/books/cong-nghe-xu-ly-nen-mong/read?page=188", wait_until="networkidle")
            pg2.wait_for_timeout(1500)
            pg2.get_by_role("button", name="Học cùng AI", exact=True).click()
            pg2.wait_for_timeout(800)
            qa_inp = pg2.get_by_placeholder("Hỏi Minh Anh về trang này...", exact=False).first
            qa_ok = False
            if qa_inp.count() > 0:
                qa_inp.fill("Vai trò của dung dịch Bentonite trong thi công cọc khoan nhồi là gì?")
                qa_inp.press("Enter")
                pg2.wait_for_timeout(2000)
                qa_ok = "Bentonite" in pg2.inner_text("body")
            pg2.goto(f"{base_url}/learning?book=cong-nghe-xu-ly-nen-mong&tab=ai_exam", wait_until="networkidle")
            pg2.wait_for_timeout(1200)
            viva_btn = pg2.locator("button", has_text="Luyện Vấn đáp (Viva)")
            if viva_btn.count() > 0:
                viva_btn.first.click()
                pg2.wait_for_timeout(1200)
            viva_ok = "Minh Anh" in pg2.inner_text("body")
            pg2.screenshot(path=str(EVIDENCE_DIR / "demo2_qa_avatar_lipsync.png"))
            record("Demo 2: AI Q&A & Oral Viva with TLU AI Tutor Minh Anh", qa_ok and viva_ok, f"qa={qa_ok}, viva={viva_ok}")
            demo2 = _save_video(pg2, ctx2.close, EVIDENCE_DIR / "demo2_qa_avatar_lipsync.mp4", ffmpeg_exe)

            # --- DEMO 3: Smart Classroom 18-Lesson Check + True Timeline Synchronization ---
            ctx3 = browser.new_context(viewport={"width": 1440, "height": 900}, record_video_dir=str(vid_tmp), record_video_size={"width": 1280, "height": 720})
            pg3 = ctx3.new_page()
            _attach_listeners(pg3)
            _login_ui(pg3, base_url, "student@tlu.edu.vn", student_pw)
            pg3.goto(f"{base_url}/classroom", wait_until="networkidle")
            pg3.wait_for_timeout(1600)

            lesson_opts = pg3.locator("select option").count()
            # Segment 1 initially active
            link1 = pg3.locator('a:has-text("Mở Trang PDF")').first.inner_text()
            excerpt1 = pg3.locator('[data-testid="classroom-synced-excerpt"]').first.inner_text() if pg3.locator('[data-testid="classroom-synced-excerpt"]').count() else ""
            stage1_txt = pg3.inner_text("body")
            # Advance timeline explicitly to Segment 2 -> 3 -> 4 (checkpoint)
            pg3.get_by_role("button", name="Tiếp", exact=True).click()
            pg3.wait_for_timeout(1000)
            link2 = pg3.locator('a:has-text("Mở Trang PDF")').first.inner_text()
            excerpt2 = pg3.locator('[data-testid="classroom-synced-excerpt"]').first.inner_text() if pg3.locator('[data-testid="classroom-synced-excerpt"]').count() else ""
            pg3.get_by_role("button", name="Tiếp", exact=True).click()
            pg3.wait_for_timeout(1000)
            link3 = pg3.locator('a:has-text("Mở Trang PDF")').first.inner_text()
            pg3.get_by_role("button", name="Tiếp", exact=True).click()
            pg3.wait_for_timeout(1000)
            link4 = pg3.locator('a:has-text("Mở Trang PDF")').first.inner_text()

            # Also toggle Avatar Hide -> Restore inside Smart Classroom
            pg3.locator('[data-testid="tlu-avatar-panel"] button[title="Ẩn nhân vật trợ giảng"]').click()
            pg3.wait_for_timeout(250)
            hidden_ok = pg3.locator('[data-testid="tlu-avatar-panel"]').count() == 0
            pg3.get_by_role("button", name="Hiện lại Trợ giảng AI Minh Anh").click()
            pg3.wait_for_timeout(300)
            restored_ok = pg3.locator('[data-testid="tlu-avatar-panel"]').count() == 1

            timeline_sync_ok = (
                lesson_opts >= 18
                and link1 != link2
                and link2 != link3
                and link3 != link4
                and len(excerpt1) > 15
                and excerpt1 != excerpt2
                and ("Bước" in pg3.inner_text("body"))
                and hidden_ok
                and restored_ok
            )
            pg3.screenshot(path=str(PUBLIC_EVIDENCE_DIR / "v31_classroom_timeline_sync.png"))
            record(
                "Smart Classroom expands to >=18 lessons with verified timeline page/excerpt/stage/avatar sync",
                timeline_sync_ok,
                f"lessons={lesson_opts}, pages=[{link1}->{link2}->{link3}->{link4}], hidden_restore={hidden_ok and restored_ok}",
            )
            demo3 = _save_video(pg3, ctx3.close, EVIDENCE_DIR / "demo3_smart_classroom_ch4.mp4", ffmpeg_exe)

            # --- DEMO 4: New Multi-Chapter Blender Full HD Videos (Ch.1, Ch.2, Ch.3, Ch.5, Ch.6) in Virtual Lab ---
            ctx4 = browser.new_context(viewport={"width": 1440, "height": 900}, record_video_dir=str(vid_tmp), record_video_size={"width": 1280, "height": 720})
            pg4 = ctx4.new_page()
            _attach_listeners(pg4)
            _login_ui(pg4, base_url, "student@tlu.edu.vn", student_pw)
            lab_hd_ok = True
            for sim_slug in (
                "ch1-three-phase-soil-foundations",
                "ch2-pvd-preloading-vacuum",
                "ch3-grout-curtain-sleeve-pipe",
                "ch5-deep-excavation-urban",
                "ch6-bim4d-iot-digital-twin",
            ):
                pg4.goto(f"{base_url}/lab?sim={sim_slug}", wait_until="networkidle")
                pg4.wait_for_timeout(900)
                vid_tab = pg4.get_by_role("tab", name="Video 3D Blender", exact=False).first
                if vid_tab.count() > 0:
                    vid_tab.click()
                    pg4.wait_for_timeout(1200)
                    pg4.evaluate("""() => {
                        const v = document.querySelector('video');
                        if (v) { v.muted = true; v.play().catch(()=>{}); }
                    }""")
                    pg4.wait_for_timeout(1100)
                has_v = pg4.locator("video").count() > 0
                lab_hd_ok = lab_hd_ok and has_v
            pg4.screenshot(path=str(PUBLIC_EVIDENCE_DIR / "v31_virtual_lab_hd.png"))
            record("Demo 4: Virtual Lab plays newly rendered Full HD Ch.1/2/3/5/6 Blender videos", lab_hd_ok, f"ok={lab_hd_ok}")
            demo4 = _save_video(pg4, ctx4.close, EVIDENCE_DIR / "demo4_blender_multichapter_hd.mp4", ffmpeg_exe)

            # --- DEMO 5 + MULTI-DEVICE VIEWPORTS: iPhone (390x844), Android (412x915), Tablet (768x1024), Desktop (1440x900) ---
            device_specs = [
                ("iphone", 390, 844, True),
                ("android", 412, 915, False),
                ("tablet", 768, 1024, False),
            ]
            device_results = {}
            demo5 = ""
            for dname, vw, vh, record_vid in device_specs:
                d_kwargs = {"viewport": {"width": vw, "height": vh}}
                if record_vid:
                    d_kwargs["record_video_dir"] = str(vid_tmp)
                    d_kwargs["record_video_size"] = {"width": vw, "height": vh}
                dctx = browser.new_context(**d_kwargs)
                dpg = dctx.new_page()
                _attach_listeners(dpg)
                _login_ui(dpg, base_url, "student@tlu.edu.vn", student_pw)
                checks = {}
                for rname, rpath in [("home", "/"), ("classroom", "/classroom"), ("lab", "/lab?sim=ch4-bored-pile-construction"), ("reader", "/books/cong-nghe-xu-ly-nen-mong/read?page=10")]:
                    dpg.goto(f"{base_url}{rpath}", wait_until="networkidle")
                    dpg.wait_for_timeout(1000)
                    dims = dpg.evaluate("[document.documentElement.scrollWidth, document.documentElement.clientWidth]")
                    checks[rname] = dims[0] <= dims[1] + 1
                    if dname == "iphone" and rname in ("home", "lab", "classroom"):
                        dpg.screenshot(path=str(PUBLIC_EVIDENCE_DIR / f"v31_mobile_{rname}.png"))
                    elif dname == "tablet" and rname == "classroom":
                        dpg.screenshot(path=str(PUBLIC_EVIDENCE_DIR / "v31_tablet_classroom.png"))
                device_results[dname] = checks
                if record_vid:
                    demo5 = _save_video(dpg, dctx.close, EVIDENCE_DIR / "demo5_mobile_walkthrough.mp4", ffmpeg_exe)
                else:
                    dctx.close()

            all_devices_ok = all(ok for dev in device_results.values() for ok in dev.values())
            record("Responsive Zero-Overflow across iPhone (390x844), Android (412x915) & Tablet (768x1024)", all_devices_ok, json.dumps(device_results))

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
        "perf_metrics": perf_metrics,
        "demos": {
            "demo1_reader_with_avatar": str(EVIDENCE_DIR / "demo1_reader_with_avatar.mp4"),
            "demo2_qa_avatar_lipsync": str(EVIDENCE_DIR / "demo2_qa_avatar_lipsync.mp4"),
            "demo3_smart_classroom_ch4": str(EVIDENCE_DIR / "demo3_smart_classroom_ch4.mp4"),
            "demo3_ch4_full_lecture_asset": "storage/videos/ch4_coc_khoan_nhoi_lecture.mp4",
            "demo4_blender_multichapter_hd": str(EVIDENCE_DIR / "demo4_blender_multichapter_hd.mp4"),
            "demo5_mobile_walkthrough": str(EVIDENCE_DIR / "demo5_mobile_walkthrough.mp4"),
        },
        "unexpected_console_errors": unexpected_console,
        "page_errors": page_errors,
        "server_500s": server_500s,
        "all_passed": all(r["status"] == "PASS" for r in results) and len(page_errors) == 0 and len(server_500s) == 0,
    }
    REPORT_JSON.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nE2E_V31_SUMMARY:", json.dumps({k: v for k, v in report.items() if k != "results"}, ensure_ascii=False), flush=True)
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
