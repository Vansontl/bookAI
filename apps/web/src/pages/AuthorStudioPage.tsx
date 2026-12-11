import React, { useEffect, useRef, useState } from "react";
import * as pdfjsLib from "pdfjs-dist";
import {
  AlertTriangle,
  Archive,
  CheckCircle2,
  Cpu,
  Download,
  FileUp,
  Layers,
  MousePointerClick,
  Plus,
  RefreshCw,
  ShieldCheck,
  Trash2,
  Upload,
} from "lucide-react";
import { apiFetch, getAuthToken } from "../lib/api";
import { useApp } from "../context/AppContext";
import { AuthGateCard } from "../components/AuthGateCard";

pdfjsLib.GlobalWorkerOptions.workerSrc = "/pdf.worker.min.mjs";

export const AuthorStudioPage: React.FC = () => {
  const { user, showToast } = useApp();
  const [books, setBooks] = useState<any[]>([]);
  const [selectedBookId, setSelectedBookId] = useState<string>("cong-nghe-xu-ly-nen-mong");
  const [bookDetail, setBookDetail] = useState<any>(null);
  const [tab, setTab] = useState<"wizard" | "hotspots" | "coverage" | "flags" | "packages">("hotspots");

  // New book wizard form
  const [newTitle, setNewTitle] = useState("");
  const [newSlug, setNewSlug] = useState("");
  const [newDomain, setNewDomain] = useState("geotechnical_foundation");
  const [newAuthors, setNewAuthors] = useState("");
  const [newAccessScope, setNewAccessScope] = useState<"public" | "authenticated" | "course" | "restricted">("authenticated");
  const [wizardStep, setWizardStep] = useState<number>(1);
  const [showAdvanced, setShowAdvanced] = useState(false);
  const [ingestFile, setIngestFile] = useState<File | null>(null);
  const [ingestChapNum, setIngestChapNum] = useState(1);
  const [ingestChapTitle, setIngestChapTitle] = useState("Chương 1");
  const [ingestResult, setIngestResult] = useState<any>(null);

  // Visual Hotspot Editor
  const [pdfDoc, setPdfDoc] = useState<pdfjsLib.PDFDocumentProxy | null>(null);
  const [editPage, setEditPage] = useState<number>(1);
  const [pageHotspots, setPageHotspots] = useState<any[]>([]);
  const [allResources, setAllResources] = useState<any[]>([]);
  const [integrityReport, setIntegrityReport] = useState<any>(null);
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const [dragBox, setDragBox] = useState<{ x1: number; y1: number; x2: number; y2: number } | null>(null);
  const [shapeMode, setShapeMode] = useState<"rect" | "polygon">("rect");
  const [polyPoints, setPolyPoints] = useState<[number, number][]>([]);
  const [newHsAnchor, setNewHsAnchor] = useState("");
  const [newHsType, setNewHsType] = useState("explanation");
  const [newHsExp, setNewHsExp] = useState("");
  const [newHsResId, setNewHsResId] = useState("");

  // Coverage Matrix & Review Flags
  const [coverage, setCoverage] = useState<any[]>([]);
  const [flags, setFlags] = useState<any[]>([]);

  // Offline AI import & Package validation
  const [offlinePayload, setOfflinePayload] = useState("");
  const [pkgPreview, setPkgPreview] = useState<any>(null);

  const loadBooks = async () => {
    const res = await apiFetch<{ items: any[] }>("/books");
    setBooks(res.items);
    if (res.items.length > 0 && !res.items.some((b) => b.id === selectedBookId || b.slug === selectedBookId)) {
      setSelectedBookId(res.items[0].id);
    }
  };

  useEffect(() => {
    loadBooks().catch(console.error);
    apiFetch<{ items: any[] }>("/resources").then((r) => setAllResources(r.items)).catch(() => undefined);
  }, []);

  useEffect(() => {
    if (!selectedBookId) return;
    Promise.all([
      apiFetch<any>(`/books/${selectedBookId}`),
      apiFetch<{ items: any[] }>(`/books/${selectedBookId}/coverage`),
      apiFetch<{ items: any[] }>(`/books/${selectedBookId}/flags`),
    ])
      .then(([det, cov, flg]) => {
        setBookDetail(det);
        setCoverage(cov.items);
        setFlags(flg.items);
      })
      .catch(console.error);
  }, [selectedBookId]);

  // Load PDF document for visual hotspot canvas
  useEffect(() => {
    if (!bookDetail?.version?.pdf_url) return;
    let active = true;
    const tok = getAuthToken();
    const task = pdfjsLib.getDocument({
      url: bookDetail.version.pdf_url,
      httpHeaders: tok ? { Authorization: `Bearer ${tok}` } : undefined,
      withCredentials: false,
    });
    task.promise.then((doc) => {
      if (active) setPdfDoc(doc);
    }).catch(() => undefined);
    return () => {
      active = false;
      task.destroy().catch(() => undefined);
    };
  }, [bookDetail?.version?.pdf_url, user]);

  const loadHotspotsOnPage = async () => {
    if (!bookDetail?.version?.id) return;
    const res = await apiFetch<{ items: any[] }>(
      `/hotspots?book_version_id=${bookDetail.version.id}&pdf_page_index=${editPage}`
    );
    setPageHotspots(res.items);
  };

  useEffect(() => {
    loadHotspotsOnPage().catch(() => undefined);
  }, [bookDetail?.version?.id, editPage]);

  useEffect(() => {
    if (!pdfDoc || !canvasRef.current || tab !== "hotspots") return;
    let cancelled = false;
    pdfDoc.getPage(editPage).then((page) => {
      if (cancelled || !canvasRef.current) return;
      const vp = page.getViewport({ scale: 1.05 });
      const cvs = canvasRef.current;
      cvs.width = vp.width;
      cvs.height = vp.height;
      const ctx = cvs.getContext("2d");
      if (ctx) page.render({ canvasContext: ctx, viewport: vp });
    });
    return () => {
      cancelled = true;
    };
  }, [pdfDoc, editPage, tab]);

  const handleCreateBook = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await apiFetch<any>("/studio/books", {
        method: "POST",
        body: JSON.stringify({
          slug: newSlug || newTitle.toLowerCase().replace(/[^a-z0-9]+/g, "-"),
          title: newTitle,
          domain: newDomain,
          authors: newAuthors.split(",").map((s) => s.trim()).filter(Boolean),
          access_scope: newAccessScope,
        }),
      });
      await loadBooks();
      setSelectedBookId(res.book_id);
      showToast("Đã tạo giáo trình mới thành công!");
      setNewTitle("");
      setNewSlug("");
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const handleIngestDocument = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!ingestFile || !bookDetail) return;
    const fd = new FormData();
    fd.append("file", ingestFile);
    fd.append("chapter_number", String(ingestChapNum));
    fd.append("chapter_title", ingestChapTitle);
    try {
      const res = await apiFetch(`/studio/books/${bookDetail.id}/ingest`, {
        method: "POST",
        body: fd,
      });
      setIngestResult(res);
      showToast("Đã nhập và lập chỉ mục tài liệu nguồn thành công!");
      const det = await apiFetch(`/books/${bookDetail.id}`);
      setBookDetail(det);
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const handleSaveDraggedHotspot = async () => {
    const hasPoly = shapeMode === "polygon" && polyPoints.length >= 3;
    if ((!dragBox && !hasPoly) || !bookDetail || !newHsAnchor.trim()) {
      showToast("Hãy kéo vùng chữ nhật hoặc chấm tối thiểu 3 đỉnh đa giác trên trang PDF và nhập văn bản neo.");
      return;
    }
    let x = 0, y = 0, w = 0.05, h = 0.05;
    if (hasPoly) {
      const xs = polyPoints.map((p) => p[0]);
      const ys = polyPoints.map((p) => p[1]);
      x = Math.min(...xs);
      y = Math.min(...ys);
      w = Math.max(0.03, Math.max(...xs) - x);
      h = Math.max(0.02, Math.max(...ys) - y);
    } else if (dragBox) {
      x = Math.min(dragBox.x1, dragBox.x2);
      y = Math.min(dragBox.y1, dragBox.y2);
      w = Math.max(0.03, Math.abs(dragBox.x2 - dragBox.x1));
      h = Math.max(0.02, Math.abs(dragBox.y2 - dragBox.y1));
    }
    try {
      await apiFetch("/hotspots", {
        method: "POST",
        body: JSON.stringify({
          book_id: bookDetail.id,
          book_version_id: bookDetail.version.id,
          pdf_page_index: editPage,
          anchor_text: newHsAnchor.trim(),
          x: Number(x.toFixed(4)),
          y: Number(y.toFixed(4)),
          w: Number(w.toFixed(4)),
          h: Number(h.toFixed(4)),
          polygon: hasPoly ? polyPoints.map((p) => [Number(p[0].toFixed(4)), Number(p[1].toFixed(4))]) : undefined,
          hotspot_type: newHsType,
          resource_ids: newHsResId ? [newHsResId] : [],
          explanation: newHsExp || undefined,
          source_ref: `Trang PDF ${editPage}`,
        }),
      });
      setDragBox(null);
      setPolyPoints([]);
      setNewHsAnchor("");
      setNewHsExp("");
      await loadHotspotsOnPage();
      showToast("Đã tạo hotspot mới ở trạng thái Nháp (Draft).");
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const nudgeHotspotGeometry = async (hs: any, dx = 0, dy = 0, dw = 0, dh = 0) => {
    const clamp = (v: number, mn: number, mx: number) => Number(Math.min(mx, Math.max(mn, v)).toFixed(4));
    const nx = clamp((hs.x || 0) + dx, 0, 0.95);
    const ny = clamp((hs.y || 0) + dy, 0, 0.95);
    const nw = clamp((hs.w || 0.05) + dw, 0.02, 1 - nx);
    const nh = clamp((hs.h || 0.03) + dh, 0.02, 1 - ny);
    try {
      await apiFetch(`/hotspots/${hs.id}`, {
        method: "PATCH",
        body: JSON.stringify({ x: nx, y: ny, w: nw, h: nh }),
      });
      await loadHotspotsOnPage();
    } catch (err: any) {
      showToast(err.message || "Không thể chỉnh tọa độ hotspot");
    }
  };

  const transitionTarget = async (targetType: string, targetId: string, toStatus: string) => {
    try {
      await apiFetch("/studio/reviews/transition", {
        method: "POST",
        body: JSON.stringify({ target_type: targetType, target_id: targetId, to_status: toStatus }),
      });
      await loadHotspotsOnPage();
      showToast(`Đã chuyển trạng thái → ${toStatus}`);
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const downloadWithAuth = async (path: string, filename: string) => {
    const token = getAuthToken();
    const resp = await fetch(`/api/v1${path}`, {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!resp.ok) {
      showToast("Tải tệp thất bại (kiểm tra quyền giảng viên/admin).");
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

  if (!user) {
    return (
      <AuthGateCard
        title="Đăng nhập để sử dụng SmartBook Author Studio"
        description="Công cụ biên tập giáo trình, nhập Word/PDF, kéo vẽ Hotspot trực quan và xuất gói .smartbook.zip dành cho Giảng viên, Tác giả và Quản trị viên."
      />
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 py-6 px-4">
      <div className="mx-auto max-w-7xl space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <div>
            <h1 className="text-xl font-extrabold text-slate-900">
              SmartBook Author Studio — Xưởng Biên soạn Giáo trình Đa ngành
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Biên tập giáo trình, nhập Word/PDF bất biến, kéo thả hotspot trực quan, kiểm duyệt phát hành và xuất gói .smartbook.zip.
            </p>
          </div>
          <select
            value={selectedBookId}
            onChange={(e) => setSelectedBookId(e.target.value)}
            className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-bold text-slate-800"
          >
            {books.map((b) => (
              <option key={b.id} value={b.id}>
                {b.title} ({b.status})
              </option>
            ))}
          </select>
        </div>

        {/* 7-Step Author Wizard Progress Bar + Mode Switcher */}
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
            <span className="font-extrabold text-slate-800">Quy trình Biên soạn Chuẩn 7 Bước:</span>
            <button
              type="button"
              onClick={() => setShowAdvanced(!showAdvanced)}
              className="rounded-lg border border-slate-200 px-2.5 py-1 text-[11px] font-semibold text-slate-600 hover:bg-slate-50"
            >
              {showAdvanced ? "Ẩn cài đặt kỹ thuật nâng cao" : "Hiện cài đặt kỹ thuật nâng cao"}
            </button>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-1.5 text-[11px] font-bold">
            {[
              { step: 1, label: "1. Tạo sách", goTab: "wizard" as const },
              { step: 2, label: "2. Nhập tài liệu", goTab: "wizard" as const },
              { step: 3, label: "3. Phân tích tự động", goTab: "wizard" as const },
              { step: 4, label: "4. Phân loại học liệu", goTab: "coverage" as const },
              { step: 5, label: "5. Biên tập Hotspot", goTab: "hotspots" as const },
              { step: 6, label: "6. Kiểm duyệt", goTab: "hotspots" as const },
              { step: 7, label: "7. Xuất bản", goTab: "wizard" as const },
            ].map((s) => (
              <button
                key={s.step}
                type="button"
                onClick={() => {
                  setWizardStep(s.step);
                  setTab(s.goTab);
                }}
                className={`rounded-xl border px-2.5 py-2 text-left transition ${
                  wizardStep === s.step
                    ? "border-[#0B4F8A] bg-sky-50 text-[#0B4F8A]"
                    : "border-slate-200 bg-slate-50 text-slate-600 hover:bg-white"
                }`}
              >
                {s.label}
              </button>
            ))}
          </div>
        </div>

        {/* Sub-nav Tabs */}
        <div className="flex flex-wrap gap-2 text-xs font-bold">
          {[
            { id: "hotspots", label: "Biên tập Hotspot trực quan", icon: MousePointerClick },
            { id: "wizard", label: "Tạo sách mới & Nhập Word/PDF", icon: FileUp },
            ...(showAdvanced
              ? [
                  { id: "coverage", label: `Ma trận phạm vi học liệu (${coverage.length})`, icon: Layers },
                  { id: "flags", label: `Đề nghị tác giả rà soát (${flags.length})`, icon: AlertTriangle },
                  { id: "packages", label: "Gói .smartbook.zip & Antigravity Offline", icon: Archive },
                ]
              : []),
          ].map((t) => {
            const Icon = t.icon;
            return (
              <button
                key={t.id}
                type="button"
                onClick={() => setTab(t.id as any)}
                className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 transition ${
                  tab === t.id ? "bg-[#0B4F8A] text-white shadow" : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                {t.label}
              </button>
            );
          })}
        </div>

        {/* VISUAL HOTSPOT EDITOR */}
        {tab === "hotspots" && bookDetail && (
          <div className="grid gap-6 lg:grid-cols-12">
            <div className="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3">
              <div className="flex items-center justify-between text-xs">
                <div className="flex items-center gap-2 font-bold">
                  <span>Trang PDF:</span>
                  <button
                    type="button"
                    onClick={() => setEditPage((p) => Math.max(1, p - 1))}
                    className="rounded border px-2 py-0.5 hover:bg-slate-50"
                  >
                    −
                  </button>
                  <input
                    type="number"
                    min={1}
                    max={bookDetail.version.total_pdf_pages}
                    value={editPage}
                    onChange={(e) => setEditPage(Math.max(1, parseInt(e.target.value, 10) || 1))}
                    className="w-16 rounded border px-2 py-0.5 text-center font-mono"
                  />
                  <button
                    type="button"
                    onClick={() => setEditPage((p) => Math.min(bookDetail.version.total_pdf_pages, p + 1))}
                    className="rounded border px-2 py-0.5 hover:bg-slate-50"
                  >
                    +
                  </button>
                  <span className="text-slate-400">/ {bookDetail.version.total_pdf_pages}</span>
                </div>
                <button
                  type="button"
                  onClick={async () => {
                    const rep = await apiFetch(`/hotspots/check-integrity?book_version_id=${bookDetail.version.id}`);
                    setIntegrityReport(rep);
                  }}
                  className="inline-flex items-center gap-1 rounded-lg bg-slate-100 px-2.5 py-1 font-bold text-slate-700 hover:bg-slate-200"
                >
                  <RefreshCw className="h-3 w-3" /> Kiểm tra toàn vẹn
                </button>
              </div>

              <div className="flex flex-wrap items-center justify-between gap-2 text-xs bg-slate-50 rounded-xl px-3 py-2 border border-slate-200">
                <div className="flex items-center gap-1.5">
                  <span className="font-bold text-slate-700">Chế độ vẽ vùng:</span>
                  <button
                    type="button"
                    onClick={() => { setShapeMode("rect"); setPolyPoints([]); }}
                    className={`rounded-lg px-2.5 py-1 font-semibold ${shapeMode === "rect" ? "bg-[#0B4F8A] text-white" : "bg-white border border-slate-200 text-slate-700"}`}
                  >
                    Hình chữ nhật (Kéo)
                  </button>
                  <button
                    type="button"
                    onClick={() => { setShapeMode("polygon"); setDragBox(null); }}
                    className={`rounded-lg px-2.5 py-1 font-semibold ${shapeMode === "polygon" ? "bg-[#0B4F8A] text-white" : "bg-white border border-slate-200 text-slate-700"}`}
                  >
                    Đa giác (Chấm {polyPoints.length} điểm)
                  </button>
                  {polyPoints.length > 0 && (
                    <button
                      type="button"
                      onClick={() => setPolyPoints([])}
                      className="text-rose-600 font-semibold hover:underline ml-1"
                    >
                      Xóa điểm
                    </button>
                  )}
                </div>
              </div>

              <div className="relative inline-block border border-slate-300 rounded overflow-hidden select-none bg-slate-100">
                <canvas
                  ref={canvasRef}
                  onMouseDown={(e) => {
                    const rect = e.currentTarget.getBoundingClientRect();
                    const nx = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width));
                    const ny = Math.min(1, Math.max(0, (e.clientY - rect.top) / rect.height));
                    if (shapeMode === "polygon") {
                      setPolyPoints((prev) => [...prev, [nx, ny]]);
                    } else {
                      setDragBox({ x1: nx, y1: ny, x2: nx, y2: ny });
                    }
                  }}
                  onMouseMove={(e) => {
                    if (shapeMode !== "rect" || !dragBox || e.buttons !== 1) return;
                    const rect = e.currentTarget.getBoundingClientRect();
                    const nx = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width));
                    const ny = Math.min(1, Math.max(0, (e.clientY - rect.top) / rect.height));
                    setDragBox({ ...dragBox, x2: nx, y2: ny });
                  }}
                  className="block max-w-full cursor-crosshair"
                />

                {pageHotspots.map((h) => (
                  <div
                    key={h.id}
                    title={`${h.anchor_text} (${h.status})`}
                    style={{
                      left: `${h.x * 100}%`,
                      top: `${h.y * 100}%`,
                      width: `${h.w * 100}%`,
                      height: `${h.h * 100}%`,
                    }}
                    className="pointer-events-none absolute border-2 border-sky-600 bg-sky-400/20 rounded-sm"
                  />
                ))}

                {dragBox && (
                  <div
                    style={{
                      left: `${Math.min(dragBox.x1, dragBox.x2) * 100}%`,
                      top: `${Math.min(dragBox.y1, dragBox.y2) * 100}%`,
                      width: `${Math.abs(dragBox.x2 - dragBox.x1) * 100}%`,
                      height: `${Math.abs(dragBox.y2 - dragBox.y1) * 100}%`,
                    }}
                    className="pointer-events-none absolute border-2 border-dashed border-amber-600 bg-amber-300/25"
                  />
                )}

                {polyPoints.length > 0 && (
                  <svg viewBox="0 0 100 100" preserveAspectRatio="none" className="pointer-events-none absolute inset-0 h-full w-full">
                    <polygon
                      points={polyPoints.map((p) => `${p[0] * 100},${p[1] * 100}`).join(" ")}
                      fill="rgba(217, 119, 6, 0.25)"
                      stroke="#D97706"
                      strokeWidth="0.7"
                      strokeDasharray="2 1"
                    />
                  </svg>
                )}
              </div>

              {integrityReport && (
                <div className="rounded-xl bg-slate-50 border border-slate-200 p-2.5 text-xs">
                  Đã kiểm tra {integrityReport.total_checked} hotspot — Số lỗi lệch tọa độ / đứt liên kết:{" "}
                  <strong>{integrityReport.issues.length}</strong>
                </div>
              )}
            </div>

            <div className="lg:col-span-5 space-y-4">
              <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-3 text-xs">
                <h2 className="text-sm font-extrabold text-slate-900">1. Tạo Hotspot mới bằng cách kéo trên trang</h2>
                <input
                  type="text"
                  value={newHsAnchor}
                  onChange={(e) => setNewHsAnchor(e.target.value)}
                  placeholder="Văn bản neo (vd: Bấc thấm đứng PVD)"
                  className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5"
                />
                <div className="grid grid-cols-2 gap-2">
                  <select
                    value={newHsType}
                    onChange={(e) => setNewHsType(e.target.value)}
                    className="rounded-lg border border-slate-200 px-2 py-1.5 font-semibold"
                  >
                    <option value="explanation">Giải thích</option>
                    <option value="term">Thuật ngữ</option>
                    <option value="model_3d">Mô hình 3D</option>
                    <option value="video_blender">Video Blender</option>
                    <option value="formula">Công thức</option>
                    <option value="diagram">Sơ đồ</option>
                    <option value="incident">Sự cố</option>
                    <option value="review_question">Câu hỏi ôn tập</option>
                  </select>
                  <select
                    value={newHsResId}
                    onChange={(e) => setNewHsResId(e.target.value)}
                    className="rounded-lg border border-slate-200 px-2 py-1.5"
                  >
                    <option value="">-- Liên kết học liệu dùng chung --</option>
                    {allResources.map((r) => (
                      <option key={r.id} value={r.id}>
                        {r.title}
                      </option>
                    ))}
                  </select>
                </div>
                <textarea
                  rows={2}
                  value={newHsExp}
                  onChange={(e) => setNewHsExp(e.target.value)}
                  placeholder="Nội dung giải thích bổ sung (tách biệt với văn bản sách gốc)..."
                  className="w-full rounded-lg border border-slate-200 p-2"
                />
                <button
                  type="button"
                  onClick={handleSaveDraggedHotspot}
                  className="w-full rounded-xl bg-[#0B4F8A] py-2 font-bold text-white hover:bg-sky-800"
                >
                  Lưu Hotspot vào trang PDF {editPage}
                </button>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm space-y-2.5 text-xs">
                <h2 className="text-sm font-extrabold text-slate-900">
                  2. Danh sách Hotspot trang {editPage} ({pageHotspots.length})
                </h2>
                <div className="space-y-2 max-h-80 overflow-y-auto">
                  {pageHotspots.map((h) => (
                    <div key={h.id} className="rounded-xl border border-slate-200 p-2.5 space-y-1.5">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-bold text-slate-900">{h.anchor_text}</span>
                        <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-bold uppercase">{h.status}</span>
                      </div>
                      <div className="text-[10px] font-mono text-slate-500">
                        x={h.x}, y={h.y}, w={h.w}, h={h.h} • {h.hotspot_type}
                      </div>
                      <div className="flex flex-wrap items-center gap-1 text-[10px]">
                        <span className="text-slate-500">Dịch/Cỡ:</span>
                        <button type="button" onClick={() => nudgeHotspotGeometry(h, -0.02, 0)} className="rounded border px-1.5 py-0.5 hover:bg-slate-50">←</button>
                        <button type="button" onClick={() => nudgeHotspotGeometry(h, 0.02, 0)} className="rounded border px-1.5 py-0.5 hover:bg-slate-50">→</button>
                        <button type="button" onClick={() => nudgeHotspotGeometry(h, 0, -0.02)} className="rounded border px-1.5 py-0.5 hover:bg-slate-50">↑</button>
                        <button type="button" onClick={() => nudgeHotspotGeometry(h, 0, 0.02)} className="rounded border px-1.5 py-0.5 hover:bg-slate-50">↓</button>
                        <button type="button" onClick={() => nudgeHotspotGeometry(h, 0, 0, 0.02, 0)} className="rounded border px-1.5 py-0.5 hover:bg-slate-50">W+</button>
                        <button type="button" onClick={() => nudgeHotspotGeometry(h, 0, 0, -0.02, 0)} className="rounded border px-1.5 py-0.5 hover:bg-slate-50">W-</button>
                        <button type="button" onClick={() => nudgeHotspotGeometry(h, 0, 0, 0, 0.02)} className="rounded border px-1.5 py-0.5 hover:bg-slate-50">H+</button>
                        <button type="button" onClick={() => nudgeHotspotGeometry(h, 0, 0, 0, -0.02)} className="rounded border px-1.5 py-0.5 hover:bg-slate-50">H-</button>
                      </div>
                      <div className="flex flex-wrap gap-1.5 pt-1">
                        {["pending_review", "approved", "published"].map((st) => (
                          <button
                            key={st}
                            type="button"
                            onClick={() => transitionTarget("hotspot", h.id, st)}
                            className="rounded border border-slate-200 px-2 py-0.5 text-[10px] font-semibold hover:bg-sky-50"
                          >
                            → {st}
                          </button>
                        ))}
                        <button
                          type="button"
                          onClick={async () => {
                            await apiFetch(`/hotspots/${h.id}`, { method: "DELETE" });
                            loadHotspotsOnPage();
                          }}
                          className="ml-auto text-rose-600 hover:underline flex items-center gap-0.5 text-[10px]"
                        >
                          <Trash2 className="h-3 w-3" /> Xóa
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* CREATE BOOK & INGEST WIZARD */}
        {tab === "wizard" && (
          <div className="grid gap-6 md:grid-cols-2">
            <form onSubmit={handleCreateBook} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3 text-xs">
              <div className="flex items-center gap-2 text-sm font-extrabold text-slate-900">
                <Plus className="h-4 w-4 text-sky-700" /> Bước 1: Tạo Giáo trình mới (Đa ngành)
              </div>
              <input
                type="text"
                required
                value={newTitle}
                onChange={(e) => setNewTitle(e.target.value)}
                placeholder="Tên giáo trình (vd: Thủy lực công trình)"
                className="w-full rounded-lg border border-slate-200 px-3 py-2"
              />
              <input
                type="text"
                value={newSlug}
                onChange={(e) => setNewSlug(e.target.value)}
                placeholder="Mã slug (tự sinh nếu bỏ trống)"
                className="w-full rounded-lg border border-slate-200 px-3 py-2 font-mono"
              />
              <select
                value={newDomain}
                onChange={(e) => setNewDomain(e.target.value)}
                className="w-full rounded-lg border border-slate-200 px-3 py-2 font-semibold"
              >
                <option value="geotechnical_foundation">Kỹ thuật xây dựng / Nền móng</option>
                <option value="hydraulics">Thủy lợi</option>
                <option value="mechanical">Cơ khí</option>
                <option value="electrical">Điện, điện tử</option>
                <option value="it">Công nghệ thông tin</option>
                <option value="economics">Kinh tế & quản lý</option>
                <option value="law">Pháp luật</option>
                <option value="basic_science">Khoa học cơ bản</option>
              </select>
              <input
                type="text"
                value={newAuthors}
                onChange={(e) => setNewAuthors(e.target.value)}
                placeholder="Danh sách tác giả (phân cách bằng dấu phẩy)"
                className="w-full rounded-lg border border-slate-200 px-3 py-2"
              />
              <select
                value={newAccessScope}
                onChange={(e) => setNewAccessScope(e.target.value as any)}
                className="w-full rounded-lg border border-slate-200 px-3 py-2 font-semibold"
              >
                <option value="authenticated">Cần đăng nhập (Mặc định khuyến nghị)</option>
                <option value="course">Theo học phần được ghi danh</option>
                <option value="restricted">Giới hạn đơn vị / lớp</option>
                <option value="public">Công khai toàn trường</option>
              </select>
              <button type="submit" className="w-full rounded-xl bg-[#0B4F8A] py-2.5 font-bold text-white hover:bg-sky-800">
                Tạo giáo trình & Phiên bản v1.0
              </button>
            </form>

            <form onSubmit={handleIngestDocument} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3 text-xs">
              <div className="flex items-center gap-2 text-sm font-extrabold text-slate-900">
                <Upload className="h-4 w-4 text-sky-700" /> Bước 2–3: Nhập tài liệu Word (.docx) hoặc PDF (.pdf)
              </div>
              <p className="text-slate-500">
                Đang chọn: <strong>{bookDetail?.title}</strong>. Tài liệu nhập sẽ tự động tính mã SHA-256, lưu bất biến và lập chỉ mục mục lục/trang.
              </p>
              <div className="grid grid-cols-3 gap-2">
                <input
                  type="number"
                  min={1}
                  value={ingestChapNum}
                  onChange={(e) => setIngestChapNum(parseInt(e.target.value, 10) || 1)}
                  className="rounded-lg border border-slate-200 px-2.5 py-1.5"
                />
                <input
                  type="text"
                  value={ingestChapTitle}
                  onChange={(e) => setIngestChapTitle(e.target.value)}
                  className="col-span-2 rounded-lg border border-slate-200 px-2.5 py-1.5"
                />
              </div>
              <input
                type="file"
                accept=".pdf,.docx"
                onChange={(e) => setIngestFile(e.target.files?.[0] || null)}
                className="w-full rounded-lg border border-slate-200 p-2"
              />
              <button
                type="submit"
                disabled={!ingestFile || !user}
                className="w-full rounded-xl bg-emerald-600 py-2.5 font-bold text-white hover:bg-emerald-700 disabled:opacity-50"
              >
                Tải lên, kiểm tra SHA-256 & Phân tích tự động
              </button>
              {bookDetail?.version?.id && (
                <button
                  type="button"
                  onClick={() => transitionTarget("book_version", bookDetail.version.id, "published")}
                  className="w-full rounded-xl border border-sky-300 bg-sky-50 py-2 font-bold text-sky-900 hover:bg-sky-100"
                >
                  Phê duyệt & Xuất bản phiên bản hiện hành
                </button>
              )}
              {ingestResult && (
                <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-3 font-mono text-[11px]">
                  Đã nhập {ingestResult.total_pdf_pages} trang PDF • SHA256: {ingestResult.source_sha256}
                </div>
              )}
            </form>
          </div>
        )}

        {/* COVERAGE MATRIX */}
        {tab === "coverage" && (
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm overflow-x-auto">
            <h2 className="text-sm font-extrabold text-slate-900 mb-3">
              Ma trận Độ bao phủ Học liệu theo Từng mục Giáo trình ({coverage.length} mục)
            </h2>
            <table className="w-full text-left text-xs border-collapse">
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50 text-slate-600">
                  <th className="p-2">Chương</th>
                  <th className="p-2">Mục</th>
                  <th className="p-2">Trang</th>
                  <th className="p-2">Phân tích</th>
                  <th className="p-2">Giải thích</th>
                  <th className="p-2">Hình</th>
                  <th className="p-2">3D / Lab</th>
                  <th className="p-2">Câu hỏi</th>
                  <th className="p-2">Kiểm duyệt</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {coverage.slice(0, 80).map((ci) => (
                  <tr key={ci.id} className="hover:bg-slate-50">
                    <td className="p-2 font-bold">C{ci.chapter_number}</td>
                    <td className="p-2">
                      <span className="font-mono text-slate-500 mr-1">{ci.section_code}</span>
                      {ci.section_title}
                    </td>
                    <td className="p-2 font-mono">{ci.pdf_page_index}</td>
                    <td className="p-2">{ci.analyzed_status}</td>
                    <td className="p-2">{ci.explanation_status}</td>
                    <td className="p-2">{ci.figure_status}</td>
                    <td className="p-2">{ci.model3d_status} / {ci.lab_status}</td>
                    <td className="p-2">{ci.question_status}</td>
                    <td className="p-2">
                      <span className="rounded bg-sky-50 px-2 py-0.5 text-[10px] font-bold text-sky-800">{ci.review_status}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* AUTHOR REVIEW FLAGS */}
        {tab === "flags" && (
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
            <div className="flex items-center gap-2 text-sm font-extrabold text-amber-900">
              <ShieldCheck className="h-4 w-4 text-amber-600" />
              Danh sách Đề nghị Tác giả Rà soát (Không tự ý sửa nguồn gốc)
            </div>
            {flags.map((f) => (
              <div key={f.id} className="rounded-xl border border-amber-200 bg-amber-50/50 p-3.5 text-xs space-y-1">
                <div className="flex items-center justify-between font-bold text-amber-950">
                  <span>Chương {f.chapter_number} • {f.location_ref} ({f.flag_type})</span>
                  <span className="rounded bg-white px-2 py-0.5 text-[10px] border border-amber-200">{f.resolution_status}</span>
                </div>
                <div className="font-mono text-[11px] bg-white p-2 rounded border border-amber-100">{f.original_snippet}</div>
                <div className="text-slate-700"><strong>Đề nghị:</strong> {f.recommendation}</div>
              </div>
            ))}
          </div>
        )}

        {/* SMARTBOOK ZIP PACKAGE & ANTIGRAVITY OFFLINE WORKFLOW */}
        {tab === "packages" && bookDetail && (
          <div className="grid gap-6 md:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3 text-xs">
              <h2 className="text-sm font-extrabold text-slate-900">Gói Giáo trình Di động (.smartbook.zip)</h2>
              <p className="text-slate-600">
                Xuất toàn bộ giáo trình (manifest JSON Schema v1.0, văn bản chỉ mục, hotspots, thuật ngữ, câu hỏi và bài tập tình huống) thành tệp nén chuẩn để lưu trữ hoặc chia sẻ sang trường khác.
              </p>
              <button
                type="button"
                onClick={() => downloadWithAuth(`/packages/${bookDetail.id}/export`, `${bookDetail.slug}.smartbook.zip`)}
                className="inline-flex items-center gap-1.5 rounded-xl bg-[#0B4F8A] px-4 py-2 font-bold text-white"
              >
                <Download className="h-4 w-4" /> Xuất gói .smartbook.zip
              </button>

              <div className="pt-3 border-t border-slate-200 space-y-2">
                <div className="font-bold">Kiểm tra & Xem trước gói .smartbook.zip:</div>
                <input
                  type="file"
                  accept=".zip"
                  onChange={async (e) => {
                    const f = e.target.files?.[0];
                    if (!f) return;
                    const fd = new FormData();
                    fd.append("file", f);
                    try {
                      const prev = await apiFetch("/packages/validate", { method: "POST", body: fd });
                      setPkgPreview(prev);
                      showToast("Gói .smartbook.zip đạt chuẩn JSON Schema!");
                    } catch (err: any) {
                      showToast(err.message);
                    }
                  }}
                />
                {pkgPreview && (
                  <pre className="rounded-lg bg-slate-900 text-emerald-300 p-3 text-[11px] overflow-x-auto">
                    {JSON.stringify(pkgPreview, null, 2)}
                  </pre>
                )}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3 text-xs">
              <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-1.5">
                <Cpu className="h-4 w-4 text-sky-700" /> Quy trình Biên tập Ngoại tuyến với Antigravity (Zero Paid API)
              </h2>
              <p className="text-slate-600">
                Xuất gói công việc JSON chứa danh mục chương và câu hỏi cần biên tập để xử lý với Antigravity, sau đó nhập ngược kết quả trở lại hàng đợi kiểm duyệt.
              </p>
              <button
                type="button"
                onClick={() => downloadWithAuth(`/studio/books/${bookDetail.id}/editorial-job`, `${bookDetail.slug}-editorial-job.json`)}
                className="inline-flex items-center gap-1.5 rounded-xl border border-slate-300 px-4 py-2 font-bold text-slate-800 hover:bg-slate-50"
              >
                <Download className="h-4 w-4" /> Xuất gói công việc Antigravity JSON
              </button>
              <textarea
                rows={5}
                value={offlinePayload}
                onChange={(e) => setOfflinePayload(e.target.value)}
                placeholder='Dán JSON kết quả: { "resources": [{ "slug": "vd-1", "title": "...", "description": "..." }] }'
                className="w-full rounded-xl border border-slate-200 p-2.5 font-mono text-[11px]"
              />
              <button
                type="button"
                onClick={async () => {
                  try {
                    const parsed = JSON.parse(offlinePayload);
                    const res = await apiFetch(`/studio/books/${bookDetail.id}/editorial-job/import`, {
                      method: "POST",
                      body: JSON.stringify(parsed),
                    });
                    showToast(`Đã nhập ${res.imported_resources} học liệu (Trạng thái: pending_review).`);
                  } catch (err: any) {
                    showToast(err.message || "JSON không hợp lệ");
                  }
                }}
                className="rounded-xl bg-emerald-600 px-4 py-2 font-bold text-white hover:bg-emerald-700"
              >
                Nhập lại học liệu vào hàng đợi kiểm duyệt
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
