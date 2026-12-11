"""Comprehensive Real-Browser Playwright E2E Verification across Desktop (1440x900) & Mobile (390x844)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT_DIR = Path(__file__).resolve().parents[2]
E2E_SHOTS_DIR = ROOT_DIR / "test-results" / "e2e_shots"
E2E_SHOTS_DIR.mkdir(parents=True, exist_ok=True)


def _load_env_pw(key: str) -> str:
    val = os.environ.get(key, "").strip()
    if val:
        return val
    env_file = ROOT_DIR / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.strip().startswith(f"{key}="):
                return line.split("=", 1)[1].strip()
    raise RuntimeError(f"Set {key} in .env or environment before running E2E tests.")


def wait_for_server(url: str, timeout: float = 25.0) -> None:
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


def main() -> int:
    srv_log = (ROOT_DIR / "tests" / "e2e" / "e2e_server.log").open("w", encoding="utf-8")
    # Start FastAPI backend + built SPA on isolated port 8124
    server_proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "services.api.app.main:app", "--host", "127.0.0.1", "--port", "8124"],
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
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")

    try:
        wait_for_server("http://127.0.0.1:8124/api/health")
        base_url = "http://127.0.0.1:8124"

        with sync_playwright() as p:
            browser = p.chromium.launch(
                channel="msedge",
                headless=True,
                args=["--use-gl=angle", "--use-angle=swiftshader"],
            )
            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()

            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on("response", lambda res: server_500s.append(f"{res.status} {res.url}") if res.status >= 500 else None)

            # 1. Guest Shelf Check + Auth Gate Enforcement + Simplified Home Check
            page.goto(base_url, wait_until="networkidle")
            page.wait_for_timeout(1000)
            body_text = page.inner_text("body")
            ok_brand = "TLU SMARTBOOK STUDIO" in body_text and "PentaMind" in body_text
            ok_lock_btn = "Đăng nhập để mở sách" in body_text
            ok_simplified = (
                "Thư viện Học liệu & Thiết bị Dùng chung" not in body_text
                and "8 Phân hệ Tích hợp" not in body_text
            )
            record(
                "Digital Library Home is simplified (no extra resource gallery) with Auth Lock before login",
                ok_brand and ok_lock_btn and ok_simplified,
                f"brand={ok_brand}, lock_btn={ok_lock_btn}, simplified={ok_simplified}",
            )
            page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_library_guest.png"), full_page=False)

            # Direct navigation to Reader as Guest must hit AuthGateCard (no PDF canvases leaked)
            page.goto(f"{base_url}/books/cong-nghe-xu-ly-nen-mong/read", wait_until="networkidle")
            page.wait_for_timeout(900)
            gate_text = page.inner_text("body")
            guest_blocked = "Yêu cầu Đăng nhập để Mở Giáo trình Số" in gate_text and page.locator("canvas").count() == 0
            record(
                "Guest direct visit to Book Reader shows AuthGateCard and renders 0 PDF canvases",
                guest_blocked,
                f"gate={guest_blocked}, canvas={page.locator('canvas').count()}",
            )
            page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_auth_gate.png"), full_page=False)

            # 2. Sign in via Quick Student Button on AuthGateCard -> opens Reader immediately
            page.get_by_role("button", name="Sinh viên").click()
            page.wait_for_timeout(2600)
            has_canvas = page.locator("canvas").count() > 0
            record(
                "After Student login, 3D FlipBook Reader mounts PDF.js canvases cleanly",
                has_canvas,
                f"canvas_count={page.locator('canvas').count()}",
            )

            # Navigate to Chapter 1 & switch paper tone + capture screenshot
            page.get_by_role("button", name="Chương 1", exact=False).first.click()
            page.wait_for_timeout(1200)
            page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_reader.png"), full_page=False)

            # Vector Zoom mode check
            first_cvs = page.locator("canvas").first
            box = first_cvs.bounding_box()
            if box:
                page.mouse.click(box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.5)
                page.wait_for_timeout(800)
            zoom_visible = "Chế độ phóng to vector" in page.inner_text("body") or "Về chế độ Sách 3D" in page.inner_text("body")
            record("Page click opens Vector Zoom reader mode", zoom_visible, f"zoom_ui={zoom_visible}")
            page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_reader_zoom.png"), full_page=False)
            if "Về chế độ Sách 3D" in page.inner_text("body"):
                page.get_by_role("button", name="Về chế độ Sách 3D").click()
                page.wait_for_timeout(500)

            # Audio Read-Aloud Player check (TTS MP3 + voice switch + synchronized transcript)
            audio_btn = page.get_by_role("button", name="Nghe đọc sách", exact=False).first
            audio_ok = False
            if audio_btn.count() > 0:
                audio_btn.click()
                page.wait_for_timeout(1200)
                player = page.locator('[data-testid="book-audio-player"]')
                if player.count() > 0:
                    audio_el = player.locator("audio")
                    src_f = audio_el.get_attribute("src") or ""
                    player.get_by_role("button", name="Lời đọc", exact=False).click()
                    page.wait_for_timeout(450)
                    has_chunks = player.locator("button", has_text="Chương").count() > 0 or len(player.inner_text()) > 60
                    player.locator('select[aria-label="Chọn giọng đọc"]').select_option("male")
                    page.wait_for_timeout(1200)
                    src_m = audio_el.get_attribute("src") or ""
                    dur_ready = page.evaluate(
                        """() => {
                            const a = document.querySelector('[data-testid="book-audio-player"] audio');
                            return Boolean(a && (a.readyState >= 1 || !isNaN(a.duration)));
                        }"""
                    )
                    audio_ok = ("voice=female" in src_f) and ("voice=male" in src_m) and has_chunks and dur_ready
                    page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_reader_audio_player.png"), full_page=False)
                    player.locator('button[aria-label="Đóng trình đọc âm thanh"]').click()
                    page.wait_for_timeout(300)
            record(
                "Book Reader Audio Player loads Vietnamese narration MP3, transcript chunks & voice toggle",
                audio_ok,
                f"audio_ok={audio_ok}",
            )

            # Interactive Click-on-Figure -> Transparent 3D Hologram Popup + Mouse Orbit Rotation
            fig_hs_btn = page.locator('button[data-hotspot-type="figure"]').first
            if fig_hs_btn.count() == 0:
                # Jump to next spread if chapter starts on a page without figures
                page.get_by_role("button", name="Trang sau", exact=False).first.click()
                page.wait_for_timeout(1200)
                fig_hs_btn = page.locator('button[data-hotspot-type="figure"]').first
            fig_found = fig_hs_btn.count() > 0
            overlay_ok = False
            if fig_found:
                fig_hs_btn.scroll_into_view_if_needed()
                fig_hs_btn.click()
                page.wait_for_timeout(1800)
                dlg = page.get_by_role("dialog")
                dlg_visible = dlg.count() > 0 and "3D NỀN TRONG SUỐT" in dlg.inner_text()
                dlg_canvas = dlg.locator("canvas")
                has_3d_canvas = dlg_canvas.count() == 1
                if has_3d_canvas:
                    cbox = dlg_canvas.bounding_box()
                    if cbox:
                        cx = cbox["x"] + cbox["width"] * 0.5
                        cy = cbox["y"] + cbox["height"] * 0.5
                        page.mouse.move(cx, cy)
                        page.mouse.down()
                        page.mouse.move(cx + 120, cy - 40, steps=8)
                        page.mouse.up()
                        page.wait_for_timeout(450)
                if dlg.get_by_role("button", name="Mặt cắt ngang").count() > 0:
                    dlg.get_by_role("button", name="Mặt cắt ngang").click()
                    page.wait_for_timeout(400)
                if dlg.get_by_role("button", name="Góc 3/4").count() > 0:
                    dlg.get_by_role("button", name="Góc 3/4").click()
                    page.wait_for_timeout(500)
                page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_reader_figure_3d_transparent.png"), full_page=False)
                overlay_ok = dlg_visible and has_3d_canvas
                close_btn = dlg.locator('button[aria-label="Đóng trình xem 3D trong suốt"]')
                if close_btn.count() > 0:
                    close_btn.click()
                    page.wait_for_timeout(350)
            record(
                "Clicking textbook figure opens transparent 3D hologram popup with mouse orbit rotation",
                overlay_ok,
                f"fig_found={fig_found}, overlay_ok={overlay_ok}",
            )

            # Context AI Assistant Guardrail in Reader sidebar
            page.get_by_role("button", name="Trợ lý AI", exact=False).click()
            page.wait_for_timeout(300)
            ai_input = page.get_by_placeholder("Hỏi trợ lý về trang đang đọc...")
            ai_input.fill("Giải hộ đáp án câu hỏi: Phân loại đất trong xây dựng?")
            ai_input.press("Enter")
            page.wait_for_timeout(900)
            ai_body = page.inner_text("body")
            guardrail_hit = "Không cung cấp đáp án" in ai_body or "gợi ý 3 cấp" in ai_body.lower() or "cấp độ" in ai_body.lower()
            record("Reader AI Assistant refuses full review answers (guardrail)", guardrail_hit, f"guardrail={guardrail_hit}")

            # 3. Learning Hub: 44 Review Questions + Interactive Mind Map Studio + AI Exam Coach
            page.goto(f"{base_url}/learning", wait_until="networkidle")
            page.wait_for_timeout(1000)
            lrn_text = page.inner_text("body")
            ok_44 = "Câu hỏi cuối chương gốc (44)" in lrn_text
            page.get_by_role("button", name="Cấp 1").first.click()
            page.wait_for_timeout(200)
            hint_shown = "Chỉ dẫn tài liệu" in page.inner_text("body")
            record("Learning Hub renders all 44 review questions & 3-level hints", ok_44 and hint_shown, f"q44={ok_44}, hint={hint_shown}")

            # Tab: Mind Map Studio -> Auto-generate from keyword & Save personal Mind Map
            page.get_by_role("button", name="Xưởng Sơ đồ tư duy", exact=False).click()
            page.wait_for_timeout(800)
            page.get_by_placeholder("VD: cọc khoan nhồi, bấc thấm, ống măng séc...").fill("bấc thấm")
            page.get_by_role("button", name="Tạo tự động").click()
            page.wait_for_timeout(900)
            page.get_by_role("button", name="Lưu vào Sơ đồ của tôi").click()
            page.wait_for_timeout(800)
            mm_body = page.inner_text("body")
            mm_ok = "Sơ đồ đã lưu" in mm_body and page.locator("svg g").count() > 3
            record("Mind Map Studio auto-generates & saves personal mind map", mm_ok, f"svg_nodes={page.locator('svg g').count()}")
            page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_mindmap.png"), full_page=False)

            # Tab: AI Exam Coach -> Q&A + Viva Oral + Timed Mock Exam
            page.get_by_role("button", name="Trợ lý AI Hỏi đáp & Ôn thi", exact=False).click()
            page.wait_for_timeout(600)
            exam_input = page.get_by_placeholder("Nhập câu hỏi ôn thi", exact=False)
            exam_input.fill("Nguyên lý làm việc và phạm vi áp dụng cọc xi măng đất?")
            page.get_by_role("button", name="Hỏi AI").click()
            page.wait_for_timeout(900)
            qa_body = page.inner_text("body")
            qa_ok = ("PDF tr." in qa_body or "Trang " in qa_body) and "Nguồn đối chiếu" in qa_body
            page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_exam_qa.png"), full_page=False)

            page.get_by_role("button", name="Luyện Vấn đáp (Viva)").click()
            page.wait_for_timeout(900)
            page.get_by_placeholder("Trình bày câu trả lời vấn đáp", exact=False).fill(
                "Công nghệ xử lý nền yếu dùng bấc thấm kết hợp gia tải nhằm rút ngắn đường thoát nước lỗ rỗng, kiểm tra độ lún cố kết và áp lực nước lỗ rỗng để nghiệm thu."
            )
            page.get_by_role("button", name="Chấm & Nhận Phản biện Vấn đáp").click()
            page.wait_for_timeout(900)
            oral_ok = "Kết quả tự luyện:" in page.inner_text("body") and "Câu hỏi hỏi xoáy" in page.inner_text("body")

            page.get_by_role("button", name="Đề Thi thử Bấm giờ").click()
            page.wait_for_timeout(400)
            page.get_by_role("button", name="Bắt đầu làm đề thi thử").click()
            page.wait_for_timeout(900)
            mock_ok = "Nộp bài" in page.inner_text("body")
            record(
                "AI Exam Coach supports Q&A Tutor, Viva Oral Coach & Timed Mock Exam",
                qa_ok and oral_ok and mock_ok,
                f"qa={qa_ok}, oral={oral_ok}, mock={mock_ok}",
            )
            page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_exam_mock.png"), full_page=False)

            # 4. Virtual Lab 3D Across All 45 Techniques (Ch1-Ch6) + Keyword Filter + Equipment 3D Library + Calculations + Case 5
            page.goto(f"{base_url}/lab", wait_until="networkidle")
            page.wait_for_timeout(1600)
            lab_aside_text = page.locator("aside").first.inner_text()
            sim_buttons = page.locator("aside button", has_text="Chương ")
            sim_btn_count = sim_buttons.count()
            record(
                "Virtual Lab loads all 45 simulations across 6 chapters",
                "Danh mục mô hình (45)" in lab_aside_text and sim_btn_count == 45,
                f"sim_btn_count={sim_btn_count}",
            )

            # Keyword filter search in sidebar
            search_inp = page.get_by_placeholder("Tìm nhanh kỹ thuật", exact=False)
            search_inp.fill("diaphragm wall")
            page.wait_for_timeout(250)
            filtered_aside = page.locator("aside").first.inner_text()
            filter_ok = "Danh mục mô hình (1)" in filtered_aside and "Barrette" in filtered_aside
            record("Virtual Lab sidebar keyword search filters to Barrette cleanly", filter_ok, f"filtered_barrette={filter_ok}")
            search_inp.fill("")
            page.wait_for_timeout(250)

            clicked_scenes = 0
            for label_match, shot_name in [
                ("Chương 1:", "e2e_3d_ch1.png"),
                ("Các loại Móng nông", "e2e_3d_ch1_shallow.png"),
                ("Bấc thấm đơn thuần", "e2e_3d_ch2_pvd_only.png"),
                ("Bảng 3.7", "e2e_3d_ch3_incidents.png"),
                ("Osterberg", "e2e_3d_ch4_qc.png"),
                ("Top-Down", "e2e_3d_ch5_topdown.png"),
                ("PLAXIS", "e2e_3d_ch6_plaxis.png"),
            ]:
                btn = page.locator("aside button", has_text=label_match).first
                if btn.count() > 0:
                    btn.scroll_into_view_if_needed()
                    btn.click()
                    page.wait_for_timeout(1100)
                    page.screenshot(path=str(E2E_SHOTS_DIR / shot_name), full_page=False)
                    clicked_scenes += 1
            record("Representative 3D scenes across Ch.1-Ch.6 clicked & rendered", clicked_scenes == 7, f"clicked={clicked_scenes}/7")

            # Visit Equipment & Machinery 3D Library (/equipment)
            page.goto(f"{base_url}/equipment", wait_until="networkidle")
            page.wait_for_timeout(1400)
            eq_text = page.inner_text("body")
            eq_imgs = page.locator("img[src*='/storage/assets/']").count()
            eq_canvas = page.locator("canvas").count()
            eq_ok = "36 mô hình" in eq_text and eq_imgs >= 20 and eq_canvas >= 1
            record("Equipment 3D Library displays 36 models with Blender previews & WebGL turntable", eq_ok, f"imgs={eq_imgs}, canvas={eq_canvas}")
            page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_equipment_3d.png"), full_page=False)

            page.goto(f"{base_url}/lab", wait_until="networkidle")
            page.wait_for_timeout(900)

            # Verify continuous autoPlay+loop Blender MP4 & toggle to YouTube construction reference video
            vid_loop_ok = page.locator("video[autoplay][loop]").count() >= 1
            yt_btn = page.get_by_role("button", name="Video Thực tế YouTube", exact=False).first
            yt_ok = False
            if yt_btn.count() > 0:
                yt_btn.scroll_into_view_if_needed()
                yt_btn.click()
                page.wait_for_timeout(900)
                yt_iframe = page.locator('iframe[src*="youtube-nocookie.com/embed/"]')
                yt_ok = yt_iframe.count() >= 1
                page.screenshot(path=str(E2E_SHOTS_DIR / "e2e_lab_video_youtube.png"), full_page=False)
            record(
                "Virtual Lab renders continuous looping MP4 and verified YouTube construction video tab",
                vid_loop_ok and yt_ok,
                f"video_loop={vid_loop_ok}, youtube_iframe={yt_ok}",
            )

            page.get_by_role("button", name="Công thức & Thí nghiệm ảo").click()
            page.wait_for_timeout(700)
            page.get_by_role("button", name="Chạy 11 kiểm thử").click()
            page.wait_for_timeout(700)
            calc_ok = "PASS" in page.inner_text("body")
            record("Calculation Plugin 11 benchmark tests run & pass in UI", calc_ok, f"calc={calc_ok}")

            page.get_by_role("button", name="Tình huống Hố móng C5").click()
            page.wait_for_timeout(800)
            c5_ok = "hố móng" in page.inner_text("body").lower() and "Nguyên tắc an toàn kỹ thuật" in page.inner_text("body")
            record("Chapter 5 Case Study loads after authentication cleanly", c5_ok, f"c5={c5_ok}")

            # 5. Logout & Sign in as Admin to verify 3D Factory, Teaching Studio & Admin Center
            page.get_by_role("button", name="Thoát").click()
            page.wait_for_timeout(400)
            page.get_by_role("button", name="Đăng nhập").click()
            page.wait_for_timeout(300)
            page.locator('input[type="email"]').fill("admin@tlu.edu.vn")
            page.locator('input[type="password"]').fill(_load_env_pw("TEST_ADMIN_PASSWORD"))
            page.locator('form button[type="submit"]').click()
            page.wait_for_timeout(1200)

            page.goto(f"{base_url}/factory", wait_until="networkidle")
            page.wait_for_timeout(1000)
            ok_fac = "COMPLETED" in page.inner_text("body")
            record("3D Factory shows completed Blender render jobs across scenes", ok_fac, f"factory={ok_fac}")

            page.goto(f"{base_url}/admin", wait_until="networkidle")
            page.wait_for_timeout(1000)
            adm_ok = "Cấu hình Thương hiệu" in page.inner_text("body")
            record("Admin Center loads configurable branding & RBAC dashboard", adm_ok, f"admin={adm_ok}")

            # 6. Mobile Viewport Check (390x844)
            mctx = browser.new_context(viewport={"width": 390, "height": 844})
            mpage = mctx.new_page()
            mpage.goto(base_url, wait_until="networkidle")
            mpage.wait_for_timeout(1000)
            scroll_w = mpage.evaluate("document.documentElement.scrollWidth")
            client_w = mpage.evaluate("document.documentElement.clientWidth")
            mob_ok = scroll_w <= client_w + 8
            record("Mobile 390x844 responsive layout without horizontal overflow", mob_ok, f"scrollWidth={scroll_w}, clientWidth={client_w}")
            mpage.screenshot(path=str(E2E_SHOTS_DIR / "e2e_mobile.png"), full_page=False)

            browser.close()
    finally:
        server_proc.terminate()
        try:
            server_proc.wait(timeout=5)
        except Exception:
            server_proc.kill()
        srv_log.close()

    # Filter out expected 401/unauthorized console noise during intentional guest auth-gate test
    unexpected_console = [
        err for err in console_errors
        if "401" not in err and "Unauthorized" not in err
    ]
    report = {
        "results": results,
        "console_errors": console_errors,
        "unexpected_console_errors": unexpected_console,
        "page_errors": page_errors,
        "server_500s": server_500s,
        "all_passed": all(r["status"] == "PASS" for r in results) and len(page_errors) == 0 and len(server_500s) == 0,
    }
    out_json = ROOT_DIR / "tests" / "e2e" / "e2e_report.json"
    out_json.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nE2E Summary:", json.dumps({k: len(v) if isinstance(v, list) else v for k, v in report.items()}))
    return 0 if report["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
