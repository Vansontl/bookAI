import React, { useCallback, useEffect, useRef, useState } from "react";
import * as pdfjsLib from "pdfjs-dist";
import {
  BookOpen,
  ChevronLeft,
  ChevronRight,
  Columns,
  Eye,
  EyeOff,
  FileText,
  Headphones,
  Maximize2,
  Minimize2,
  RotateCcw,
  Sparkles,
  Volume2,
  VolumeX,
  ZoomIn,
  ZoomOut,
} from "lucide-react";
import type { HotspotItem } from "../types";
import { getAuthToken } from "../lib/api";

pdfjsLib.GlobalWorkerOptions.workerSrc = "/pdf.worker.min.mjs";

const HOTSPOT_STYLE: Record<string, { label: string; color: string; bg: string }> = {
  term: { label: "Thuật ngữ", color: "#0284C7", bg: "rgba(14,165,233,0.16)" },
  explanation: { label: "Giải thích", color: "#2563EB", bg: "rgba(37,99,235,0.14)" },
  figure: { label: "Hình ảnh gốc", color: "#059669", bg: "rgba(16,185,129,0.15)" },
  diagram: { label: "Sơ đồ", color: "#0D9488", bg: "rgba(13,148,136,0.15)" },
  model_3d: { label: "Mô hình 3D", color: "#7C3AED", bg: "rgba(124,58,237,0.16)" },
  video_blender: { label: "Video Blender", color: "#9333EA", bg: "rgba(147,51,234,0.16)" },
  sequence: { label: "Trình tự", color: "#D97706", bg: "rgba(217,119,6,0.15)" },
  formula: { label: "Công thức", color: "#DC2626", bg: "rgba(220,38,38,0.14)" },
  incident: { label: "Sự cố", color: "#E11D48", bg: "rgba(225,29,72,0.16)" },
  review_question: { label: "Câu hỏi ôn tập", color: "#EA580C", bg: "rgba(234,88,12,0.16)" },
  case_study: { label: "Tình huống", color: "#B45309", bg: "rgba(180,83,9,0.16)" },
};

function playSubtleFlipSound() {
  try {
    const AudioCtx = window.AudioContext || (window as any).webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    const len = ctx.sampleRate * 0.09;
    const buf = ctx.createBuffer(1, len, ctx.sampleRate);
    const data = buf.getChannelData(0);
    for (let i = 0; i < len; i++) {
      data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (len * 0.35)) * 0.12;
    }
    const src = ctx.createBufferSource();
    src.buffer = buf;
    const filter = ctx.createBiquadFilter();
    filter.type = "bandpass";
    filter.frequency.value = 1400;
    src.connect(filter);
    filter.connect(ctx.destination);
    src.start();
  } catch {
    // Audio optional
  }
}

interface PageCanvasProps {
  pdfDoc: pdfjsLib.PDFDocumentProxy | null;
  pageNum: number;
  targetWidth: number;
  zoomScale?: number;
  hotspots: HotspotItem[];
  showHotspots: boolean;
  onSelectHotspot: (h: HotspotItem) => void;
  onBlankClick?: (pageNum: number) => void;
  highlightQuery?: string;
  enableTextLayer?: boolean;
  onTextSelection?: (text: string, pageNum: number) => void;
}

const PdfPageView: React.FC<PageCanvasProps> = ({
  pdfDoc,
  pageNum,
  targetWidth,
  zoomScale = 1,
  hotspots,
  showHotspots,
  onSelectHotspot,
  onBlankClick,
  highlightQuery,
  enableTextLayer = false,
  onTextSelection,
}) => {
  const canvasRef = useRef<HTMLCanvasElement | null>(null);
  const textLayerRef = useRef<HTMLDivElement | null>(null);
  const [dims, setDims] = useState<{ w: number; h: number }>({ w: targetWidth, h: Math.round(targetWidth * 1.414) });
  const renderTaskRef = useRef<any>(null);

  useEffect(() => {
    if (!pdfDoc || pageNum < 1 || pageNum > pdfDoc.numPages) return;
    let cancelled = false;

    const renderPage = async () => {
      try {
        const page = await pdfDoc.getPage(pageNum);
        if (cancelled) return;
        const baseVp = page.getViewport({ scale: 1 });
        const displayScale = (targetWidth / baseVp.width) * zoomScale;
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const viewport = page.getViewport({ scale: displayScale });
        const renderVp = page.getViewport({ scale: displayScale * dpr });

        setDims({ w: Math.round(viewport.width), h: Math.round(viewport.height) });
        const canvas = canvasRef.current;
        if (!canvas) return;
        const ctx = canvas.getContext("2d");
        if (!ctx) return;

        if (renderTaskRef.current) {
          try {
            renderTaskRef.current.cancel();
          } catch {
            // ignore
          }
        }
        canvas.width = Math.round(renderVp.width);
        canvas.height = Math.round(renderVp.height);
        canvas.style.width = `${Math.round(viewport.width)}px`;
        canvas.style.height = `${Math.round(viewport.height)}px`;

        const task = page.render({ canvasContext: ctx, viewport: renderVp });
        renderTaskRef.current = task;
        await task.promise;
        if (cancelled) return;

        // Render selectable text layer + keyword highlights in zoom mode
        if (textLayerRef.current && enableTextLayer) {
          const tl = textLayerRef.current;
          tl.innerHTML = "";
          const tc = await page.getTextContent();
          if (cancelled) return;
          const qLow = (highlightQuery || "").trim().toLowerCase();
          for (const item of tc.items as any[]) {
            if (!item.str) continue;
            const tx = pdfjsLib.Util.transform(viewport.transform, item.transform);
            const span = document.createElement("span");
            const fontH = Math.hypot(tx[2], tx[3]) || Math.abs(tx[0]) || 10;
            span.textContent = item.str;
            span.style.left = `${tx[4]}px`;
            span.style.top = `${tx[5] - fontH * 0.85}px`;
            span.style.fontSize = `${fontH}px`;
            span.style.fontFamily = "sans-serif";
            if (qLow && item.str.toLowerCase().includes(qLow)) {
              span.style.backgroundColor = "rgba(250, 204, 21, 0.45)";
              span.style.borderRadius = "2px";
            }
            tl.appendChild(span);
          }
        }
      } catch {
        // cancelled render
      }
    };

    renderPage();
    return () => {
      cancelled = true;
      if (renderTaskRef.current) {
        try {
          renderTaskRef.current.cancel();
        } catch {
          // ignore
        }
      }
    };
  }, [pdfDoc, pageNum, targetWidth, zoomScale, enableTextLayer, highlightQuery]);

  const handleContainerClick = (e: React.MouseEvent) => {
    const sel = window.getSelection()?.toString().trim();
    if (sel) return;
    if (onBlankClick) onBlankClick(pageNum);
  };

  const handleMouseUp = () => {
    if (!onTextSelection) return;
    const sel = window.getSelection()?.toString().trim();
    if (sel && sel.length >= 2) {
      onTextSelection(sel, pageNum);
    }
  };

  return (
    <div
      className="relative bg-white select-none overflow-hidden shadow-inner"
      style={{ width: dims.w, height: dims.h }}
      onClick={handleContainerClick}
      onMouseUp={handleMouseUp}
    >
      <canvas ref={canvasRef} className="block" />
      {enableTextLayer && <div ref={textLayerRef} className="pdf-text-layer" />}

      {showHotspots &&
        hotspots.map((hs) => {
          const st = HOTSPOT_STYLE[hs.hotspot_type] || HOTSPOT_STYLE.explanation;
          const isFigure3D =
            hs.hotspot_type === "figure" ||
            hs.hotspot_type === "diagram" ||
            hs.hotspot_type === "image";
          const is3D = isFigure3D || hs.hotspot_type === "model_3d" || hs.hotspot_type === "video_blender";
          return (
            <button
              key={hs.id}
              type="button"
              data-hotspot-type={hs.hotspot_type}
              aria-label={is3D ? `Xem 3D: ${hs.anchor_text}` : `${st.label}: ${hs.anchor_text}`}
              title={
                is3D
                  ? `Nhấp để bật mô hình 3D nền trong suốt (kéo chuột xoay 360°): ${hs.anchor_text}`
                  : `${st.label}: ${hs.anchor_text}`
              }
              onClick={(e) => {
                e.stopPropagation();
                onSelectHotspot(hs);
              }}
              className={`group absolute rounded transition focus:outline-none focus:ring-2 focus:ring-emerald-400 ${
                isFigure3D
                  ? "z-20 hover:z-30 cursor-pointer hover:bg-emerald-500/15 hover:shadow-[0_0_0_2px_rgba(16,185,129,0.4)]"
                  : "z-10 hover:z-20 hover:scale-[1.02] focus:ring-sky-500"
              }`}
              style={{
                left: `${hs.x * 100}%`,
                top: `${hs.y * 100}%`,
                width: `${hs.w * 100}%`,
                height: `${hs.h * 100}%`,
                border: isFigure3D ? "1.5px dashed rgba(5, 150, 105, 0.72)" : `1.5px solid ${st.color}`,
                backgroundColor: isFigure3D ? "rgba(16, 185, 129, 0.03)" : st.bg,
              }}
            >
              <span
                className={`pointer-events-none absolute -top-2.5 -right-1 rounded px-1.5 py-0 text-[9px] font-bold text-white shadow ${
                  isFigure3D ? "bg-gradient-to-r from-emerald-600 to-teal-600 group-hover:scale-105 transition-transform" : ""
                }`}
                style={isFigure3D ? undefined : { backgroundColor: st.color }}
              >
                {isFigure3D ? "3D ↻ Xoay" : st.label}
              </span>
            </button>
          );
        })}
    </div>
  );
};

interface ReaderProps {
  bookTitle: string;
  coverUrl?: string;
  pdfUrl: string;
  totalPages: number;
  currentPage: number;
  printedPageNumber?: number | null;
  onPageChange: (page: number) => void;
  hotspotsByPage: Record<number, HotspotItem[]>;
  onSelectHotspot: (hs: HotspotItem) => void;
  onTextAction?: (action: string, selectedText: string, pageNum: number) => void;
  reduceMotion: boolean;
  highlightQuery?: string;
  onReadPageAudio?: (pageNum: number) => void;
  isAudioReading?: boolean;
  externalFocusMode?: boolean;
}

export const Book3DFlipReader: React.FC<ReaderProps> = ({
  bookTitle,
  coverUrl,
  pdfUrl,
  totalPages,
  currentPage,
  printedPageNumber,
  onPageChange,
  hotspotsByPage,
  onSelectHotspot,
  onTextAction,
  reduceMotion,
  highlightQuery,
  onReadPageAudio,
  isAudioReading = false,
  externalFocusMode = false,
}) => {
  const [pdfDoc, setPdfDoc] = useState<pdfjsLib.PDFDocumentProxy | null>(null);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [bookOpen, setBookOpen] = useState(true);
  const [viewMode, setViewMode] = useState<"book" | "zoom">("book");
  const [spreadMode, setSpreadMode] = useState<"double" | "single">(() =>
    typeof window !== "undefined" && window.innerWidth < 1024 ? "single" : "double"
  );
  const [showHotspots, setShowHotspots] = useState(true);
  const [soundEnabled, setSoundEnabled] = useState(false); // Default OFF per spec
  const [flipAnim, setFlipAnim] = useState<"next" | "prev" | null>(null);
  const [zoomScale, setZoomScale] = useState(1.25);
  const [zoomPage, setZoomPage] = useState(currentPage);
  const [isFullscreen, setIsFullscreen] = useState(false);
  const [jumpInput, setJumpInput] = useState(String(currentPage));
  const [selectedSnippet, setSelectedSnippet] = useState<{ text: string; page: number } | null>(null);
  const [cornerCurlPct, setCornerCurlPct] = useState(0);
  const [paperTone, setPaperTone] = useState<"light" | "sepia" | "dark">("light");

  const stageRef = useRef<HTMLDivElement | null>(null);
  const zoomScrollRef = useRef<HTMLDivElement | null>(null);
  const touchStartX = useRef<number | null>(null);

  useEffect(() => {
    setJumpInput(String(currentPage));
    if (externalFocusMode) {
      setZoomPage(currentPage);
    }
  }, [currentPage, externalFocusMode]);

  useEffect(() => {
    if (externalFocusMode) {
      setBookOpen(true);
      setZoomPage(currentPage);
      setViewMode("zoom");
    } else {
      setViewMode("book");
    }
  }, [externalFocusMode]);

  useEffect(() => {
    let cancelled = false;
    const tok = getAuthToken();
    const task = pdfjsLib.getDocument({
      url: pdfUrl,
      httpHeaders: tok ? { Authorization: `Bearer ${tok}` } : undefined,
      withCredentials: false,
    });
    task.promise
      .then((doc) => {
        if (!cancelled) {
          setPdfDoc(doc);
          setLoadError(null);
        }
      })
      .catch((err) => {
        if (!cancelled) setLoadError(err?.message || "Không tải được tệp PDF giáo trình.");
      });
    return () => {
      cancelled = true;
      task.destroy();
    };
  }, [pdfUrl]);

  // Preload adjacent pages quietly
  useEffect(() => {
    if (!pdfDoc) return;
    [currentPage - 1, currentPage + 1, currentPage + 2].forEach((p) => {
      if (p >= 1 && p <= pdfDoc.numPages) {
        pdfDoc.getPage(p).catch(() => undefined);
      }
    });
  }, [pdfDoc, currentPage]);

  const goPage = useCallback(
    (target: number) => {
      const clamped = Math.max(1, Math.min(totalPages || 1, target));
      if (clamped === currentPage) return;
      if (!reduceMotion && viewMode === "book") {
        setFlipAnim(clamped > currentPage ? "next" : "prev");
        setTimeout(() => setFlipAnim(null), 260);
      }
      if (soundEnabled) playSubtleFlipSound();
      onPageChange(clamped);
      if (viewMode === "zoom") setZoomPage(clamped);
    },
    [totalPages, currentPage, reduceMotion, viewMode, soundEnabled, onPageChange]
  );

  const stepSize = viewMode === "book" && spreadMode === "double" ? 2 : 1;

  // Keyboard navigation
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const tag = (e.target as HTMLElement)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA") return;
      if (e.key === "ArrowRight") goPage(currentPage + stepSize);
      else if (e.key === "ArrowLeft") goPage(currentPage - stepSize);
      else if (e.key === "Escape" && viewMode === "zoom") setViewMode("book");
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [currentPage, stepSize, goPage, viewMode]);

  const openZoomAt = (pageNum: number) => {
    setZoomPage(pageNum);
    setViewMode("zoom");
  };

  const toggleFullscreen = async () => {
    if (!stageRef.current) return;
    if (!document.fullscreenElement) {
      await stageRef.current.requestFullscreen().catch(() => undefined);
      setIsFullscreen(true);
    } else {
      await document.exitFullscreen().catch(() => undefined);
      setIsFullscreen(false);
    }
  };

  const leftPageNum = spreadMode === "double" ? (currentPage % 2 === 1 ? currentPage : currentPage - 1) : currentPage;
  const rightPageNum = spreadMode === "double" ? leftPageNum + 1 : 0;
  const readRatio = Math.max(0.05, Math.min(0.95, currentPage / Math.max(1, totalPages)));
  const leftStackPx = Math.round(readRatio * 18);
  const rightStackPx = Math.round((1 - readRatio) * 18);

  return (
    <div ref={stageRef} className="flex flex-col h-full bg-slate-100 rounded-xl border border-slate-200 overflow-hidden">
      {/* Reader Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 bg-white px-3 py-2 text-xs">
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => setBookOpen(!bookOpen)}
            className="inline-flex items-center gap-1 rounded-md border border-slate-200 px-2 py-1 font-medium text-slate-700 hover:bg-slate-50"
          >
            <BookOpen className="h-3.5 w-3.5 text-sky-700" />
            {bookOpen ? "Đóng bìa" : "Mở sách"}
          </button>

          {viewMode === "book" ? (
            <button
              type="button"
              onClick={() => setSpreadMode(spreadMode === "double" ? "single" : "double")}
              className="inline-flex items-center gap-1 rounded-md border border-slate-200 px-2 py-1 font-medium text-slate-700 hover:bg-slate-50"
            >
              {spreadMode === "double" ? <FileText className="h-3.5 w-3.5" /> : <Columns className="h-3.5 w-3.5" />}
              {spreadMode === "double" ? "1 trang" : "2 trang"}
            </button>
          ) : (
            <button
              type="button"
              onClick={() => {
                onPageChange(zoomPage);
                setViewMode("book");
              }}
              className="inline-flex items-center gap-1 rounded-md bg-sky-700 px-2.5 py-1 font-semibold text-white hover:bg-sky-800"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              Về chế độ Sách 3D
            </button>
          )}

          <button
            type="button"
            onClick={() => setShowHotspots(!showHotspots)}
            className={`inline-flex items-center gap-1 rounded-md border px-2 py-1 font-semibold ${
              showHotspots ? "border-sky-300 bg-sky-50 text-sky-800" : "border-slate-200 text-slate-600"
            }`}
          >
            {showHotspots ? <Eye className="h-3.5 w-3.5" /> : <EyeOff className="h-3.5 w-3.5" />}
            {showHotspots ? "Hotspot: Bật" : "Bản gốc thuần"}
          </button>

          <button
            type="button"
            onClick={() => setSoundEnabled(!soundEnabled)}
            title="Âm thanh lật trang (mặc định tắt)"
            className="inline-flex items-center gap-1 rounded-md border border-slate-200 px-2 py-1 text-slate-600 hover:bg-slate-50"
          >
            {soundEnabled ? <Volume2 className="h-3.5 w-3.5 text-sky-700" /> : <VolumeX className="h-3.5 w-3.5" />}
          </button>

          {onReadPageAudio && (
            <button
              type="button"
              onClick={() => onReadPageAudio(viewMode === "zoom" ? zoomPage : currentPage)}
              title="Phát âm thanh đọc nội dung trang đang xem"
              className={`inline-flex items-center gap-1 rounded-md border px-2 py-1 font-semibold transition ${
                isAudioReading
                  ? "border-emerald-400 bg-emerald-50 text-emerald-800 shadow-sm"
                  : "border-sky-200 bg-sky-50/70 text-[#0B4F8A] hover:bg-sky-100"
              }`}
            >
              <Headphones className="h-3.5 w-3.5" />
              <span>{isAudioReading ? "Đang đọc..." : "Nghe đọc trang"}</span>
            </button>
          )}

          <select
            value={paperTone}
            onChange={(e) => setPaperTone(e.target.value as any)}
            aria-label="Màu nền đọc sách"
            className="rounded-md border border-slate-200 bg-white px-2 py-1 text-[11px] font-semibold text-slate-700"
          >
            <option value="light">Giấy sáng</option>
            <option value="sepia">Dịu mắt (Sepia)</option>
            <option value="dark">Ban đêm</option>
          </select>
        </div>

        {/* Navigation + Page Jump */}
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            aria-label="Trang trước"
            onClick={() => goPage(currentPage - stepSize)}
            disabled={currentPage <= 1}
            className="rounded-md border border-slate-200 p-1 text-slate-700 hover:bg-slate-50 disabled:opacity-40"
          >
            <ChevronLeft className="h-4 w-4" />
          </button>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const num = parseInt(jumpInput, 10);
              if (!isNaN(num)) goPage(num);
            }}
            className="flex items-center gap-1"
          >
            <input
              aria-label="Số trang PDF"
              value={jumpInput}
              onChange={(e) => setJumpInput(e.target.value)}
              className="w-12 rounded border border-slate-300 px-1.5 py-0.5 text-center font-semibold"
            />
            <span className="text-slate-500">
              / {totalPages}
              {printedPageNumber ? ` (Tr. in ${printedPageNumber})` : ""}
            </span>
          </form>
          <button
            type="button"
            aria-label="Trang sau"
            onClick={() => goPage(currentPage + stepSize)}
            disabled={currentPage >= totalPages}
            className="rounded-md border border-slate-200 p-1 text-slate-700 hover:bg-slate-50 disabled:opacity-40"
          >
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>

        {/* Zoom Controls */}
        <div className="flex items-center gap-1">
          {viewMode === "zoom" && (
            <>
              <button
                type="button"
                aria-label="Thu nhỏ"
                onClick={() => setZoomScale((z) => Math.max(0.5, +(z - 0.25).toFixed(2)))}
                className="rounded border border-slate-200 p-1 hover:bg-slate-50"
              >
                <ZoomOut className="h-3.5 w-3.5" />
              </button>
              <span className="w-12 text-center font-semibold text-slate-700">{Math.round(zoomScale * 100)}%</span>
              <button
                type="button"
                aria-label="Phóng to"
                onClick={() => setZoomScale((z) => Math.min(4.0, +(z + 0.25).toFixed(2)))}
                className="rounded border border-slate-200 p-1 hover:bg-slate-50"
              >
                <ZoomIn className="h-3.5 w-3.5" />
              </button>
              <button
                type="button"
                onClick={() => setZoomScale(1.45)}
                className="rounded border border-slate-200 px-2 py-0.5 text-[11px] hover:bg-slate-50"
              >
                Vừa rộng
              </button>
            </>
          )}
          <button
            type="button"
            aria-label="Toàn màn hình"
            onClick={toggleFullscreen}
            className="rounded border border-slate-200 p-1 text-slate-600 hover:bg-slate-50"
          >
            {isFullscreen ? <Minimize2 className="h-3.5 w-3.5" /> : <Maximize2 className="h-3.5 w-3.5" />}
          </button>
        </div>
      </div>

      {/* Main Stage */}
      {loadError ? (
        <div className="flex-1 flex items-center justify-center p-8 text-sm text-red-700">{loadError}</div>
      ) : !bookOpen ? (
        <div className="flex-1 flex flex-col items-center justify-center p-8 bg-gradient-to-br from-slate-200 to-slate-100">
          <div
            onClick={() => setBookOpen(true)}
            className="book-3d-card cursor-pointer relative h-96 w-64 rounded-r-lg shadow-2xl border border-slate-300 bg-white overflow-hidden"
          >
            <div className="absolute left-0 top-0 bottom-0 w-3.5 bg-[#07345C]" />
            <img src={coverUrl || "/tlu_logo.png"} alt={bookTitle} className="h-full w-full object-cover pl-3" />
          </div>
          <button
            type="button"
            onClick={() => setBookOpen(true)}
            className="mt-5 rounded-xl bg-[#0B4F8A] px-5 py-2.5 text-sm font-semibold text-white shadow-lg hover:bg-sky-800"
          >
            Mở bìa sách & Đọc tiếp trang {currentPage}
          </button>
        </div>
      ) : viewMode === "zoom" ? (
        <div ref={zoomScrollRef} className="relative flex-1 overflow-auto bg-slate-700/90 p-6 flex flex-col items-center">
          <div className="mb-3 rounded-full bg-slate-900/80 px-3 py-1 text-[11px] text-slate-200">
            Chế độ phóng to vector ({Math.round(zoomScale * 100)}%) • Bôi đen văn bản để tra cứu hoặc ghi chú • Nhấn ESC để về Sách 3D
          </div>
          <div className="shadow-2xl border border-slate-400">
            <PdfPageView
              pdfDoc={pdfDoc}
              pageNum={zoomPage}
              targetWidth={595}
              zoomScale={zoomScale}
              hotspots={hotspotsByPage[zoomPage] || []}
              showHotspots={showHotspots}
              onSelectHotspot={onSelectHotspot}
              highlightQuery={highlightQuery}
              enableTextLayer={true}
              onTextSelection={(txt, pg) => setSelectedSnippet({ text: txt, page: pg })}
            />
          </div>

          {selectedSnippet && onTextAction && (
            <div className="fixed bottom-8 left-1/2 -translate-x-1/2 z-50 flex flex-wrap items-center gap-1.5 rounded-xl bg-slate-900 px-3 py-2 text-xs text-white shadow-2xl border border-slate-700">
              <span className="max-w-[180px] truncate text-sky-300 font-medium">“{selectedSnippet.text}”</span>
              {[
                ["speak", "Đọc đoạn này"],
                ["explain", "Giải thích"],
                ["diagram", "Hình minh họa"],
                ["model", "Mô hình 3D"],
                ["note", "Thêm ghi chú"],
                ["assistant", "Hỏi trợ lý"],
              ].map(([act, lbl]) => (
                <button
                  key={act}
                  type="button"
                  onClick={() => {
                    onTextAction(act, selectedSnippet.text, selectedSnippet.page);
                    setSelectedSnippet(null);
                  }}
                  className="rounded-md bg-slate-800 px-2 py-1 hover:bg-sky-700 font-semibold"
                >
                  {lbl}
                </button>
              ))}
              <button type="button" onClick={() => setSelectedSnippet(null)} className="ml-1 text-slate-400 hover:text-white">
                ✕
              </button>
            </div>
          )}
        </div>
      ) : (
        <div
          className="relative flex-1 overflow-auto flex items-center justify-center p-4 md:p-6 bg-gradient-to-b from-slate-200/80 to-slate-300/70"
          onTouchStart={(e) => {
            touchStartX.current = e.touches[0].clientX;
          }}
          onTouchEnd={(e) => {
            if (touchStartX.current === null) return;
            const dx = e.changedTouches[0].clientX - touchStartX.current;
            if (dx < -45) goPage(currentPage + stepSize);
            else if (dx > 45) goPage(currentPage - stepSize);
            touchStartX.current = null;
          }}
        >
          <div
            className={`relative flex items-stretch rounded-lg shadow-[0_22px_50px_rgba(15,23,42,0.28)] transition-transform duration-300 ${
              flipAnim === "next" ? "-rotate-y-2 scale-[0.99]" : flipAnim === "prev" ? "rotate-y-2 scale-[0.99]" : ""
            }`}
            style={{
              borderLeft: `${leftStackPx}px solid #e2e8f0`,
              borderRight: `${rightStackPx}px solid #e2e8f0`,
              filter:
                paperTone === "sepia"
                  ? "sepia(0.28) brightness(0.98)"
                  : paperTone === "dark"
                  ? "invert(0.9) hue-rotate(180deg)"
                  : undefined,
            }}
          >
            {/* Left Page */}
            <div className="relative cursor-zoom-in border-r border-slate-300">
              <PdfPageView
                pdfDoc={pdfDoc}
                pageNum={leftPageNum}
                targetWidth={spreadMode === "double" ? 410 : 480}
                hotspots={hotspotsByPage[leftPageNum] || []}
                showHotspots={showHotspots}
                onSelectHotspot={onSelectHotspot}
                onBlankClick={(pg) => openZoomAt(pg)}
              />
              {spreadMode === "double" && (
                <div className="pointer-events-none absolute inset-y-0 right-0 w-7 bg-gradient-to-l from-slate-900/15 to-transparent" />
              )}
            </div>

            {/* Right Page (in double spread) */}
            {spreadMode === "double" && rightPageNum <= totalPages && (
              <div className="relative cursor-zoom-in">
                <PdfPageView
                  pdfDoc={pdfDoc}
                  pageNum={rightPageNum}
                  targetWidth={410}
                  hotspots={hotspotsByPage[rightPageNum] || []}
                  showHotspots={showHotspots}
                  onSelectHotspot={onSelectHotspot}
                  onBlankClick={(pg) => openZoomAt(pg)}
                />
                <div className="pointer-events-none absolute inset-y-0 left-0 w-7 bg-gradient-to-r from-slate-900/15 to-transparent" />

                {/* Interactive Draggable Corner Peel Handle */}
                <button
                  type="button"
                  title="Kéo hoặc kích góc trang để lật sang trang sau"
                  onMouseEnter={() => setCornerCurlPct(100)}
                  onMouseLeave={() => setCornerCurlPct(0)}
                  onClick={(e) => {
                    e.stopPropagation();
                    goPage(currentPage + stepSize);
                  }}
                  className="absolute bottom-0 right-0 h-10 w-10 bg-gradient-to-tl from-slate-300 via-white to-transparent opacity-80 hover:opacity-100 transition-all"
                  style={{
                    clipPath: "polygon(100% 0, 0 100%, 100% 100%)",
                    transform: cornerCurlPct > 0 && !reduceMotion ? "scale(1.35)" : "scale(1)",
                  }}
                />
              </div>
            )}
          </div>

          <div className="pointer-events-none absolute bottom-2 left-1/2 -translate-x-1/2 rounded-full bg-white/90 px-3 py-1 text-[11px] text-slate-600 shadow border border-slate-200 flex items-center gap-1.5">
            <Sparkles className="h-3 w-3 text-sky-600" />
            Kích khoảng trống trên trang để phóng to đọc rõ nét • Kích vào Hotspot màu để mở học liệu
          </div>
        </div>
      )}
    </div>
  );
};
