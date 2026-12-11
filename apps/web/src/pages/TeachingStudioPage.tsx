import React, { useEffect, useRef, useState } from "react";
import * as pdfjsLib from "pdfjs-dist";
import {
  BookOpen,
  Download,
  Eraser,
  Maximize2,
  PenTool,
  Plus,
  Presentation,
  QrCode,
  Sparkles,
  Trash2,
  Users,
} from "lucide-react";
import { apiFetch, getAuthToken } from "../lib/api";
import { useApp } from "../context/AppContext";
import { Web3DViewer } from "../components/Web3DViewer";
import { AuthGateCard } from "../components/AuthGateCard";
import { LessonStudioBuilder } from "../components/classroom/LessonStudioBuilder";
import { SmartClassroomPlayer } from "../components/classroom/SmartClassroomPlayer";

pdfjsLib.GlobalWorkerOptions.workerSrc = "/pdf.worker.min.mjs";

export const TeachingStudioPage: React.FC = () => {
  const { user, showToast } = useApp();
  const [books, setBooks] = useState<any[]>([]);
  const [sims, setSims] = useState<any[]>([]);
  const [lessons, setLessons] = useState<any[]>([]);
  const [classes, setClasses] = useState<any[]>([]);
  const [tab, setTab] = useState<"projector" | "smart_classroom" | "lesson_studio" | "lessons" | "classes">("projector");

  // Projector annotation pen canvas
  const projContainerRef = useRef<HTMLDivElement | null>(null);
  const drawCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const [penActive, setPenActive] = useState(false);
  const [penColor, setPenColor] = useState("#EF4444");
  const isDrawingRef = useRef(false);
  const [projBookId, setProjBookId] = useState("cong-nghe-xu-ly-nen-mong");
  const [projPage, setProjPage] = useState(11);
  const [projSimSlug, setProjSimSlug] = useState("");
  const [qrSvg, setQrSvg] = useState<string>("");
  const projPdfCanvasRef = useRef<HTMLCanvasElement | null>(null);
  const [projPdfDoc, setProjPdfDoc] = useState<pdfjsLib.PDFDocumentProxy | null>(null);

  // Lesson Plan Builder
  const [lessonTitle, setLessonTitle] = useState("");
  const [lessonItems, setLessonItems] = useState<any[]>([]);
  const [itemTitle, setItemTitle] = useState("");
  const [itemType, setItemType] = useState("page");
  const [itemNotes, setItemNotes] = useState("");

  // Classroom & Assignments
  const [clsCode, setClsCode] = useState("");
  const [clsName, setClsName] = useState("");
  const [activeClassId, setActiveClassId] = useState("");
  const [assignTitle, setAssignTitle] = useState("");
  const [assignType, setAssignType] = useState("reading");
  const [classProgress, setClassProgress] = useState<any[]>([]);
  const [excelFile, setExcelFile] = useState<File | null>(null);

  const loadBase = async () => {
    try {
      const [bRes, sRes, lRes] = await Promise.all([
        apiFetch<{ items: any[] }>("/books"),
        apiFetch<{ items: any[] }>("/lab/simulations"),
        apiFetch<{ items: any[] }>("/teaching/lessons"),
      ]);
      setBooks(bRes.items);
      setSims(sRes.items);
      if (sRes.items.length > 0 && !projSimSlug) setProjSimSlug(sRes.items[0].slug);
      setLessons(lRes.items);
    } catch (e) {
      console.error(e);
    }
    if (user) {
      apiFetch<{ items: any[] }>("/teaching/classes")
        .then((cRes) => {
          setClasses(cRes.items);
          if (cRes.items.length > 0 && !activeClassId) setActiveClassId(cRes.items[0].id);
        })
        .catch(() => undefined);
    }
  };

  useEffect(() => {
    loadBase();
  }, [user]);

  useEffect(() => {
    if (!activeClassId || !user) return;
    apiFetch<{ students: any[] }>(`/teaching/classes/${activeClassId}/progress`)
      .then((r) => setClassProgress(r.students))
      .catch(() => setClassProgress([]));
  }, [activeClassId, user]);

  useEffect(() => {
    if (!user) return;
    let active = true;
    const tok = getAuthToken();
    const task = pdfjsLib.getDocument({
      url: `/api/v1/books/${projBookId}/pdf`,
      httpHeaders: tok ? { Authorization: `Bearer ${tok}` } : undefined,
      withCredentials: false,
    });
    task.promise.then((doc) => {
      if (active) setProjPdfDoc(doc);
    }).catch(() => undefined);
    return () => {
      active = false;
      task.destroy().catch(() => undefined);
    };
  }, [projBookId, user]);

  useEffect(() => {
    if (!projPdfDoc || !projPdfCanvasRef.current || tab !== "projector") return;
    let cancelled = false;
    const pg = Math.max(1, Math.min(projPage, projPdfDoc.numPages));
    projPdfDoc.getPage(pg).then((page) => {
      if (cancelled || !projPdfCanvasRef.current) return;
      const baseVp = page.getViewport({ scale: 1 });
      const scale = 460 / baseVp.width;
      const vp = page.getViewport({ scale });
      const cvs = projPdfCanvasRef.current;
      cvs.width = vp.width;
      cvs.height = vp.height;
      const ctx = cvs.getContext("2d");
      if (ctx) page.render({ canvasContext: ctx, viewport: vp });
    });
    return () => {
      cancelled = true;
    };
  }, [projPdfDoc, projPage, tab]);

  const activeSim = sims.find((s) => s.slug === projSimSlug) || sims[0];

  const downloadAuthFile = async (path: string, filename: string) => {
    const token = getAuthToken();
    const resp = await fetch(`/api/v1${path}`, { headers: token ? { Authorization: `Bearer ${token}` } : {} });
    if (!resp.ok) {
      showToast("Không thể xuất tệp (cần tài khoản Giảng viên/Admin).");
      return;
    }
    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  };

  const loadQrForPage = async () => {
    const url = `${window.location.origin}/books/${projBookId}/read?page=${projPage}`;
    const svg = await apiFetch<string>(`/teaching/qr?url=${encodeURIComponent(url)}`);
    setQrSvg(svg);
  };

  const saveLessonPlan = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!lessonTitle.trim()) return;
    try {
      await apiFetch("/teaching/lessons", {
        method: "POST",
        body: JSON.stringify({ title: lessonTitle.trim(), book_id: projBookId, items: lessonItems }),
      });
      setLessonTitle("");
      setLessonItems([]);
      await loadBase();
      showToast("Đã lưu Kế hoạch Bài giảng.");
    } catch (err: any) {
      showToast(err.message);
    }
  };

  if (!user) {
    return (
      <AuthGateCard
        title="Đăng nhập để mở SmartBook Teaching Studio"
        description="Chế độ trình chiếu máy chiếu kèm bút vẽ bảng, soạn Lesson Plan (xuất PPTX/DOCX/PDF/QR) và quản lý lớp học dành cho Giảng viên & Sinh viên."
      />
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 py-6 px-4">
      <div className="mx-auto max-w-7xl space-y-6">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-xl font-extrabold text-slate-900">
              SmartBook Teaching Studio — Trình chiếu Lớp học, Soạn Bài giảng & Quản lý Lớp
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Hỗ trợ giảng viên trình chiếu toàn màn hình kèm bút vẽ trực tiếp, soạn Lesson Plan (xuất PPTX/DOCX/PDF/QR) và theo dõi lớp học.
            </p>
          </div>
          <div className="flex flex-wrap gap-2 text-xs font-bold">
            {[
              { id: "projector", label: "Trình chiếu lớp học (Bút vẽ)", icon: Presentation },
              { id: "smart_classroom", label: "Lớp học Thông minh 3D", icon: Sparkles },
              { id: "lesson_studio", label: "Lesson Studio & Render", icon: BookOpen },
              { id: "lessons", label: `Kế hoạch & Xuất (${lessons.length})`, icon: BookOpen },
              { id: "classes", label: `Lớp học & Giao bài (${classes.length})`, icon: Users },
            ].map((t) => {
              const Icon = t.icon;
              return (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setTab(t.id as any)}
                  className={`inline-flex items-center gap-1.5 rounded-xl px-4 py-2 transition ${
                    tab === t.id ? "bg-[#0B4F8A] text-white shadow" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  {t.label}
                </button>
              );
            })}
          </div>
        </div>

        {/* PROJECTOR / PRESENTATION STAGE WITH LIVE DRAWING OVERLAY */}
        {tab === "projector" && (
          <div ref={projContainerRef} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 pb-3 text-xs">
              <div className="flex flex-wrap items-center gap-2">
                <select
                  value={projBookId}
                  onChange={(e) => setProjBookId(e.target.value)}
                  className="rounded-lg border border-slate-200 px-2.5 py-1.5 font-bold"
                >
                  {books.map((b) => (
                    <option key={b.id} value={b.id}>{b.title}</option>
                  ))}
                </select>
                <span className="font-semibold">Trang chiếu PDF:</span>
                <input
                  type="number"
                  min={1}
                  value={projPage}
                  onChange={(e) => setProjPage(Math.max(1, parseInt(e.target.value, 10) || 1))}
                  className="w-16 rounded-lg border border-slate-200 px-2 py-1 font-mono"
                />
                <select
                  value={projSimSlug}
                  onChange={(e) => setProjSimSlug(e.target.value)}
                  className="rounded-lg border border-slate-200 px-2.5 py-1.5 font-semibold"
                >
                  {sims.map((s) => (
                    <option key={s.slug} value={s.slug}>3D: Ch.{s.chapter_number} — {s.title}</option>
                  ))}
                </select>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => setPenActive(!penActive)}
                  className={`inline-flex items-center gap-1 rounded-lg px-3 py-1.5 font-bold ${
                    penActive ? "bg-rose-600 text-white" : "border border-slate-200 text-slate-700"
                  }`}
                >
                  <PenTool className="h-3.5 w-3.5" /> {penActive ? "Đang bật bút vẽ bảng" : "Bật bút vẽ trình chiếu"}
                </button>
                {["#EF4444", "#0EA5E9", "#F59E0B", "#10B981"].map((c) => (
                  <button
                    key={c}
                    type="button"
                    onClick={() => setPenColor(c)}
                    className={`h-5 w-5 rounded-full border-2 ${penColor === c ? "border-slate-900 scale-110" : "border-white"}`}
                    style={{ backgroundColor: c }}
                  />
                ))}
                <button
                  type="button"
                  onClick={() => {
                    const ctx = drawCanvasRef.current?.getContext("2d");
                    if (ctx && drawCanvasRef.current) ctx.clearRect(0, 0, drawCanvasRef.current.width, drawCanvasRef.current.height);
                  }}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 font-semibold"
                >
                  <Eraser className="h-3.5 w-3.5" /> Xóa nét vẽ
                </button>
                <button
                  type="button"
                  onClick={loadQrForPage}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 font-semibold"
                >
                  <QrCode className="h-3.5 w-3.5" /> Tạo QR trang chiếu
                </button>
                <button
                  type="button"
                  onClick={() => projContainerRef.current?.requestFullscreen().catch(() => undefined)}
                  className="inline-flex items-center gap-1 rounded-lg bg-[#0B4F8A] px-3 py-1.5 font-bold text-white"
                >
                  <Maximize2 className="h-3.5 w-3.5" /> Toàn màn hình máy chiếu
                </button>
              </div>
            </div>

            <div className="relative grid lg:grid-cols-12 gap-4">
              <div className="lg:col-span-5 rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-xs font-extrabold text-[#0B4F8A]">Đường dẫn nhanh tới trang sách</span>
                  <a
                    href={`/books/${projBookId}/read?page=${projPage}`}
                    target="_blank"
                    rel="noreferrer"
                    className="text-xs font-bold text-sky-700 hover:underline"
                  >
                    Mở trình đọc trang {projPage} ↗
                  </a>
                </div>
                <div className="max-h-[460px] overflow-auto rounded-lg border border-slate-300 bg-white flex justify-center p-2">
                  <canvas ref={projPdfCanvasRef} className="max-w-full h-auto" />
                </div>
                {qrSvg && (
                  <div className="flex items-center gap-3 rounded-xl bg-white p-2.5 border border-slate-200">
                    <div className="w-20 h-20 shrink-0" dangerouslySetInnerHTML={{ __html: qrSvg }} />
                    <div className="text-[11px] text-slate-600">
                      Sinh viên quét mã QR này bằng điện thoại để mở trực tiếp <strong>Trang {projPage}</strong> ngay trên lớp.
                    </div>
                  </div>
                )}
              </div>

              <div className="lg:col-span-7">
                {activeSim && <Web3DViewer simulation={activeSim} />}
              </div>

              {/* Transparent Live Whiteboard Canvas Overlay */}
              <canvas
                ref={drawCanvasRef}
                width={1200}
                height={520}
                onMouseDown={(e) => {
                  if (!penActive) return;
                  isDrawingRef.current = true;
                  const rect = e.currentTarget.getBoundingClientRect();
                  const ctx = e.currentTarget.getContext("2d");
                  if (ctx) {
                    ctx.strokeStyle = penColor;
                    ctx.lineWidth = 3;
                    ctx.lineCap = "round";
                    ctx.beginPath();
                    ctx.moveTo(
                      ((e.clientX - rect.left) / rect.width) * e.currentTarget.width,
                      ((e.clientY - rect.top) / rect.height) * e.currentTarget.height
                    );
                  }
                }}
                onMouseMove={(e) => {
                  if (!penActive || !isDrawingRef.current) return;
                  const rect = e.currentTarget.getBoundingClientRect();
                  const ctx = e.currentTarget.getContext("2d");
                  if (ctx) {
                    ctx.lineTo(
                      ((e.clientX - rect.left) / rect.width) * e.currentTarget.width,
                      ((e.clientY - rect.top) / rect.height) * e.currentTarget.height
                    );
                    ctx.stroke();
                  }
                }}
                onMouseUp={() => {
                  isDrawingRef.current = false;
                }}
                className={`absolute inset-0 h-full w-full z-20 ${
                  penActive ? "pointer-events-auto cursor-crosshair" : "pointer-events-none"
                }`}
              />
            </div>
          </div>
        )}

        {/* LESSON PLAN BUILDER & PPTX/DOCX/PDF EXPORT */}
        {tab === "lessons" && (
          <div className="grid gap-6 lg:grid-cols-12">
            <form onSubmit={saveLessonPlan} className="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3 text-xs">
              <h2 className="text-sm font-extrabold text-slate-900">Xây dựng Kế hoạch Bài giảng (Lesson Plan)</h2>
              <input
                type="text"
                required
                value={lessonTitle}
                onChange={(e) => setLessonTitle(e.target.value)}
                placeholder="Tiêu đề buổi giảng (vd: Tuần 4 — Thi công bấc thấm & cố kết chân không)"
                className="w-full rounded-lg border border-slate-200 px-3 py-2"
              />
              <div className="rounded-xl bg-slate-50 border border-slate-200 p-3 space-y-2">
                <div className="font-bold">Thêm mục vào chuỗi bài giảng:</div>
                <div className="grid grid-cols-3 gap-2">
                  <select value={itemType} onChange={(e) => setItemType(e.target.value)} className="rounded border px-2 py-1">
                    <option value="page">Trang sách</option>
                    <option value="simulation">Mô hình 3D</option>
                    <option value="formula">Công thức</option>
                    <option value="review_question">Câu hỏi lớp</option>
                  </select>
                  <input
                    type="text"
                    value={itemTitle}
                    onChange={(e) => setItemTitle(e.target.value)}
                    placeholder="Tên mục / Slide..."
                    className="col-span-2 rounded border px-2 py-1"
                  />
                </div>
                <input
                  type="text"
                  value={itemNotes}
                  onChange={(e) => setItemNotes(e.target.value)}
                  placeholder="Ghi chú giảng dạy (Speaker Notes)"
                  className="w-full rounded border px-2 py-1"
                />
                <button
                  type="button"
                  onClick={() => {
                    if (!itemTitle.trim()) return;
                    setLessonItems([...lessonItems, { type: itemType, title: itemTitle.trim(), notes: itemNotes }]);
                    setItemTitle("");
                    setItemNotes("");
                  }}
                  className="inline-flex items-center gap-1 rounded-lg bg-slate-800 px-3 py-1 font-bold text-white"
                >
                  <Plus className="h-3 w-3" /> Thêm vào giáo án
                </button>
              </div>

              <div className="space-y-1.5">
                {lessonItems.map((it, idx) => (
                  <div key={idx} className="flex items-center justify-between rounded-lg border border-slate-200 px-2.5 py-1.5">
                    <span>
                      <strong>{idx + 1}.</strong> [{it.type}] {it.title}
                    </span>
                    <button type="button" onClick={() => setLessonItems(lessonItems.filter((_, i) => i !== idx))} className="text-rose-600">
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>

              <button type="submit" disabled={!user} className="w-full rounded-xl bg-[#0B4F8A] py-2.5 font-bold text-white disabled:opacity-50">
                Lưu Lesson Plan lên hệ thống
              </button>
            </form>

            <div className="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3 text-xs">
              <h2 className="text-sm font-extrabold text-slate-900">Danh sách Bài giảng & Xuất học liệu giảng dạy</h2>
              {lessons.map((lp) => (
                <div key={lp.id} className="rounded-xl border border-slate-200 p-4 space-y-2">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="font-bold text-sm text-slate-900">{lp.title}</div>
                    <div className="flex gap-1.5">
                      {(["pptx", "docx", "pdf"] as const).map((fmt) => (
                        <button
                          key={fmt}
                          type="button"
                          onClick={() => downloadAuthFile(`/teaching/lessons/${lp.id}/export?format=${fmt}`, `${lp.id}.${fmt}`)}
                          className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 font-bold uppercase hover:bg-sky-50"
                        >
                          <Download className="h-3 w-3" /> .{fmt}
                        </button>
                      ))}
                    </div>
                  </div>
                  <div className="text-slate-500">Số slide/mục: {(lp.items || []).length}</div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* CLASSES, EXCEL ROSTER & PROGRESS */}
        {tab === "classes" && (
          <div className="grid gap-6 lg:grid-cols-12">
            <div className="lg:col-span-5 space-y-4 text-xs">
              <form
                onSubmit={async (e) => {
                  e.preventDefault();
                  try {
                    await apiFetch("/teaching/classes", {
                      method: "POST",
                      body: JSON.stringify({ code: clsCode, name: clsName }),
                    });
                    setClsCode("");
                    setClsName("");
                    await loadBase();
                    showToast("Đã tạo lớp học phần mới.");
                  } catch (err: any) {
                    showToast(err.message);
                  }
                }}
                className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-2.5"
              >
                <div className="font-extrabold text-sm text-slate-900">Tạo Lớp học phần</div>
                <input
                  type="text"
                  required
                  value={clsCode}
                  onChange={(e) => setClsCode(e.target.value)}
                  placeholder="Mã lớp (vd: 65CX-XLM)"
                  className="w-full rounded-lg border px-2.5 py-1.5"
                />
                <input
                  type="text"
                  required
                  value={clsName}
                  onChange={(e) => setClsName(e.target.value)}
                  placeholder="Tên lớp học phần"
                  className="w-full rounded-lg border px-2.5 py-1.5"
                />
                <button type="submit" disabled={!user} className="w-full rounded-lg bg-[#0B4F8A] py-2 font-bold text-white disabled:opacity-50">
                  Tạo lớp học
                </button>
              </form>

              {activeClassId && (
                <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-2.5">
                  <div className="font-extrabold text-sm text-slate-900">Nhập danh sách sinh viên từ Excel (.xlsx)</div>
                  <p className="text-slate-500">Cột A: Email, Cột B: Họ tên, Cột C: Mã sinh viên.</p>
                  <input type="file" accept=".xlsx" onChange={(e) => setExcelFile(e.target.files?.[0] || null)} />
                  <button
                    type="button"
                    disabled={!excelFile}
                    onClick={async () => {
                      if (!excelFile) return;
                      const fd = new FormData();
                      fd.append("file", excelFile);
                      const res = await apiFetch(`/teaching/classes/${activeClassId}/members/import-excel`, {
                        method: "POST",
                        body: fd,
                      });
                      showToast(`Đã thêm ${res.added_members} sinh viên vào lớp.`);
                      loadBase();
                    }}
                    className="w-full rounded-lg bg-emerald-600 py-2 font-bold text-white disabled:opacity-50"
                  >
                    Nhập danh sách sinh viên Excel
                  </button>

                  <div className="pt-2 border-t border-slate-200 space-y-2">
                    <div className="font-bold">Giao bài đọc / thực hành cho lớp:</div>
                    <input
                      type="text"
                      value={assignTitle}
                      onChange={(e) => setAssignTitle(e.target.value)}
                      placeholder="Tên nhiệm vụ học tập..."
                      className="w-full rounded-lg border px-2.5 py-1.5"
                    />
                    <div className="flex gap-2">
                      <select value={assignType} onChange={(e) => setAssignType(e.target.value)} className="rounded-lg border px-2 py-1">
                        <option value="reading">Đọc chương sách</option>
                        <option value="lab">Thực hành 3D</option>
                        <option value="case_study">Tình huống C5</option>
                      </select>
                      <button
                        type="button"
                        onClick={async () => {
                          if (!assignTitle.trim()) return;
                          await apiFetch("/teaching/assignments", {
                            method: "POST",
                            body: JSON.stringify({ class_id: activeClassId, title: assignTitle.trim(), assignment_type: assignType }),
                          });
                          setAssignTitle("");
                          loadBase();
                          showToast("Đã giao nhiệm vụ cho lớp.");
                        }}
                        className="flex-1 rounded-lg bg-[#0B4F8A] py-1.5 font-bold text-white"
                      >
                        Giao nhiệm vụ
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>

            <div className="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4 text-xs">
              <div className="flex items-center justify-between">
                <div className="font-extrabold text-sm text-slate-900">Theo dõi hoàn thành của lớp</div>
                <select
                  value={activeClassId}
                  onChange={(e) => setActiveClassId(e.target.value)}
                  className="rounded-lg border px-2.5 py-1 font-bold"
                >
                  {classes.map((c) => (
                    <option key={c.id} value={c.id}>{c.code} — {c.name} ({c.member_count} SV)</option>
                  ))}
                </select>
              </div>
              {classProgress.length === 0 ? (
                <p className="text-slate-500">Chưa có sinh viên hoặc bạn cần đăng nhập bằng tài khoản Giảng viên.</p>
              ) : (
                <table className="w-full text-left border-collapse">
                  <thead>
                    <tr className="border-b bg-slate-50">
                      <th className="p-2">Họ tên</th>
                      <th className="p-2">Email</th>
                      <th className="p-2">Tiến độ đọc TB</th>
                      <th className="p-2">Số bài tự luận đã nộp</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y">
                    {classProgress.map((st) => (
                      <tr key={st.user_id}>
                        <td className="p-2 font-bold">{st.full_name}</td>
                        <td className="p-2 text-slate-500">{st.email}</td>
                        <td className="p-2 font-bold text-sky-800">{st.avg_reading_pct}%</td>
                        <td className="p-2">{st.submitted_responses}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          </div>
        )}

        {tab === "smart_classroom" && <SmartClassroomPlayer initialBookId={projBookId} />}

        {tab === "lesson_studio" && <LessonStudioBuilder />}
      </div>
    </div>
  );
};
