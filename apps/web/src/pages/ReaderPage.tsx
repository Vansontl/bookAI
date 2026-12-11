import React, { useCallback, useEffect, useState } from "react";
import { Link, useParams, useSearchParams } from "react-router-dom";
import {
  ArrowLeft,
  BookOpen,
  Bookmark,
  Bot,
  Box,
  Calculator,
  ChevronRight,
  Download,
  FileText,
  GraduationCap,
  Headphones,
  Layers,
  ListTree,
  MessageSquare,
  MoreHorizontal,
  Network,
  PanelLeftClose,
  PanelLeftOpen,
  PanelRightClose,
  PanelRightOpen,
  Search,
  Sparkles,
  Trash2,
} from "lucide-react";
import { apiFetch, getAuthToken, withMediaToken } from "../lib/api";
import { offlineDb } from "../lib/offlineDb";
import { useApp } from "../context/AppContext";
import type { HotspotItem, ResourceItem } from "../types";
import { Book3DFlipReader } from "../components/Book3DFlipReader";
import { BookAudioPlayer, type CustomSnippetRequest } from "../components/BookAudioPlayer";
import { AuthGateCard } from "../components/AuthGateCard";
import { Transparent3DFigureOverlay, type Figure3DTarget } from "../components/three/Transparent3DFigureOverlay";
import { ReaderTutorPanel } from "../components/reader/ReaderTutorPanel";

export const ReaderPage: React.FC = () => {
  const { bookId } = useParams<{ bookId: string }>();
  const [searchParams, setSearchParams] = useSearchParams();
  const { user, authLoading, reduceMotion, showToast, branding } = useApp();

  const [book, setBook] = useState<any>(null);
  const [requiresAuth, setRequiresAuth] = useState(false);
  const [currentPage, setCurrentPage] = useState<number>(
    Math.max(1, parseInt(searchParams.get("page") || "1", 10) || 1)
  );
  const [bookClosed, setBookClosed] = useState(false);

  const [leftOpen, setLeftOpen] = useState(() => (typeof window !== "undefined" ? window.innerWidth >= 1024 : true));
  const [rightOpen, setRightOpen] = useState(() => (typeof window !== "undefined" ? window.innerWidth >= 1024 : true));
  const [leftTab, setLeftTab] = useState<"toc" | "search" | "bookmarks">("toc");
  const [rightTab, setRightTab] = useState<"resources" | "ai" | "glossary" | "notes">("resources");

  const [pageBundle, setPageBundle] = useState<any>(null);
  const [hotspotsByPage, setHotspotsByPage] = useState<Record<number, HotspotItem[]>>({});
  const [selectedHotspot, setSelectedHotspot] = useState<HotspotItem | null>(null);
  const [figure3DOverlay, setFigure3DOverlay] = useState<Figure3DTarget | null>(null);
  const [readerMode, setReaderMode] = useState<"3d" | "focus" | "listen" | "tutor">("3d");
  const [moreMenuOpen, setMoreMenuOpen] = useState(false);
  const [pendingTutorSnippet, setPendingTutorSnippet] = useState<CustomSnippetRequest | null>(null);

  // Audio Read-Aloud state
  const [audioOpen, setAudioOpen] = useState(false);
  const [audioPlayTrigger, setAudioPlayTrigger] = useState(0);
  const [isAudioPlaying, setIsAudioPlaying] = useState(false);
  const [customAudioSnippet, setCustomAudioSnippet] = useState<CustomSnippetRequest | null>(null);

  // Search state
  const [searchQuery, setSearchQuery] = useState("");
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [highlightQuery, setHighlightQuery] = useState<string>("");

  // Bookmarks & Notes
  const [bookmarks, setBookmarks] = useState<any[]>([]);
  const [annotations, setAnnotations] = useState<any[]>([]);
  const [noteInput, setNoteInput] = useState("");
  const [noteSelectedText, setNoteSelectedText] = useState("");

  // AI Assistant state
  const [aiQuery, setAiQuery] = useState("");
  const [learningMode, setLearningMode] = useState("visual");
  const [aiMessages, setAiMessages] = useState<any[]>([]);
  const [aiLoading, setAiLoading] = useState(false);

  // Glossary state
  const [glossary, setGlossary] = useState<any[]>([]);
  const [glossaryFilter, setGlossaryFilter] = useState("");

  // Load book metadata, hotspots & glossary
  useEffect(() => {
    if (authLoading) return;
    let active = true;
    setRequiresAuth(false);
    const loadBook = async () => {
      try {
        const b = await apiFetch<any>(`/books/${bookId}`);
        if (!active) return;
        setBook(b);
        const versionId = b.version.id;
        const [hsResp, glResp] = await Promise.all([
          apiFetch<{ items: HotspotItem[] }>(`/hotspots?book_version_id=${versionId}`),
          apiFetch<{ items: any[] }>(`/learning/books/${b.id}/glossary`),
        ]);
        if (!active) return;
        const grouped: Record<number, HotspotItem[]> = {};
        for (const h of hsResp.items) {
          const pg = h.pdf_page_index || 1;
          if (!grouped[pg]) grouped[pg] = [];
          grouped[pg].push(h);
        }
        setHotspotsByPage(grouped);
        setGlossary(glResp.items);

        // Resume page from URL or local/server progress
        if (!searchParams.get("page")) {
          if (b.reading_progress?.last_pdf_page > 1) {
            setCurrentPage(b.reading_progress.last_pdf_page);
          } else {
            const loc = await offlineDb.readingState.get(versionId);
            if (loc?.lastPdfPage) setCurrentPage(loc.lastPdfPage);
          }
        }
      } catch (e: any) {
        if (active && (!user || String(e?.message || "").includes("đăng nhập") || String(e?.message || "").includes("401"))) {
          setRequiresAuth(true);
        }
      }
    };
    loadBook();
    return () => {
      active = false;
    };
  }, [bookId, user, authLoading]);

  // Load current page bundle (hotspots, figures, tables, equations, resources)
  useEffect(() => {
    if (!book) return;
    let active = true;
    const loadPage = async () => {
      try {
        const bundle = await apiFetch<any>(`/books/${book.id}/pages/${currentPage}`);
        if (active) setPageBundle(bundle);
      } catch (e) {
        console.error(e);
      }
    };
    loadPage();

    // Sync reading progress locally and to server if signed in
    offlineDb.readingState
      .put({ bookVersionId: book.version.id, lastPdfPage: currentPage, updatedAt: Date.now() })
      .catch(() => undefined);

    if (user) {
      apiFetch("/learning/progress", {
        method: "PUT",
        body: JSON.stringify({ book_version_id: book.version.id, last_pdf_page: currentPage }),
      }).catch(() => undefined);
    }
    return () => {
      active = false;
    };
  }, [book, currentPage, user]);

  // Load bookmarks and annotations
  const loadPersonalNotebook = useCallback(async () => {
    if (!book) return;
    if (user) {
      try {
        const [bmRes, anRes] = await Promise.all([
          apiFetch<{ items: any[] }>(`/learning/bookmarks?book_version_id=${book.version.id}`),
          apiFetch<{ items: any[] }>(`/learning/annotations?book_version_id=${book.version.id}`),
        ]);
        setBookmarks(bmRes.items);
        setAnnotations(anRes.items);
        return;
      } catch {
        // Fallback to offline
      }
    }
    const localNotes = await offlineDb.localNotes.where("bookVersionId").equals(book.version.id).toArray();
    setAnnotations(
      localNotes.map((n) => ({
        id: `local-${n.id}`,
        pdf_page_index: n.pdfPage,
        note_text: n.noteText,
        selected_text: n.selectedText,
      }))
    );
  }, [book, user]);

  useEffect(() => {
    loadPersonalNotebook();
  }, [loadPersonalNotebook]);

  const jumpToPage = useCallback(
    (page: number) => {
      setBookClosed(false);
      setCurrentPage(page);
      setSelectedHotspot(null);
      setSearchParams({ page: String(page) }, { replace: true });
    },
    [setSearchParams]
  );

  const runSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!book || !searchQuery.trim()) return;
    try {
      const res = await apiFetch<any>(`/books/${book.id}/search?q=${encodeURIComponent(searchQuery.trim())}`);
      setSearchResults(res.pages || res.items || []);
      setHighlightQuery(searchQuery.trim());
    } catch (err: any) {
      showToast(err.message || "Lỗi tìm kiếm");
    }
  };

  const addBookmark = async () => {
    if (!book) return;
    if (!user) {
      showToast("Hãy đăng nhập để đồng bộ dấu trang lên tài khoản.");
      return;
    }
    try {
      await apiFetch("/learning/bookmarks", {
        method: "POST",
        body: JSON.stringify({
          book_version_id: book.version.id,
          pdf_page_index: currentPage,
          printed_page_number: pageBundle?.page?.printed_page_number,
          label: `Trang PDF ${currentPage}`,
        }),
      });
      await loadPersonalNotebook();
      showToast("Đã lưu dấu trang.");
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const saveNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!book || !noteInput.trim()) return;
    if (user) {
      try {
        await apiFetch("/learning/annotations", {
          method: "POST",
          body: JSON.stringify({
            book_version_id: book.version.id,
            pdf_page_index: currentPage,
            printed_page_number: pageBundle?.page?.printed_page_number,
            selected_text: noteSelectedText || undefined,
            note_text: noteInput.trim(),
          }),
        });
        setNoteInput("");
        setNoteSelectedText("");
        await loadPersonalNotebook();
        showToast("Đã lưu ghi chú học tập.");
        return;
      } catch (err: any) {
        showToast(err.message);
      }
    }
    await offlineDb.localNotes.add({
      bookVersionId: book.version.id,
      pdfPage: currentPage,
      noteText: noteInput.trim(),
      selectedText: noteSelectedText || undefined,
      createdAt: Date.now(),
    });
    setNoteInput("");
    setNoteSelectedText("");
    await loadPersonalNotebook();
    showToast("Đã lưu ghi chú cục bộ trên trình duyệt (IndexedDB).");
  };

  const sendAiMessage = async (customPrompt?: string, snippet?: string): Promise<any> => {
    const qText = (customPrompt ?? aiQuery).trim();
    if (!book || !qText) return null;
    setAiLoading(true);
    setAiMessages((prev) => [...prev, { role: "user", text: qText, page: currentPage }]);
    if (!customPrompt) setAiQuery("");
    try {
      const ch = book.chapters.find(
        (c: any) => currentPage >= c.pdf_page_start && currentPage <= c.pdf_page_end
      );
      const resp = await apiFetch<any>("/learning/assistant/query", {
        method: "POST",
        body: JSON.stringify({
          book_id: book.id,
          query: qText,
          chapter_number: ch?.chapter_number,
          pdf_page_index: currentPage,
          selected_text: snippet,
          learning_mode: learningMode,
        }),
      });
      setAiMessages((prev) => [...prev, { role: "assistant", data: resp }]);
      return resp;
    } catch (err: any) {
      setAiMessages((prev) => [...prev, { role: "error", text: err.message }]);
      return null;
    } finally {
      setAiLoading(false);
    }
  };

  const handleTextSelectionAction = (action: string, text: string, pageNum: number) => {
    if (action === "speak") {
      setReaderMode("listen");
      setRightOpen(true);
      setRightTab("ai");
      setPendingTutorSnippet({ id: Date.now(), text, pageNum });
      return;
    }
    setRightOpen(true);
    if (action === "note") {
      setRightTab("notes");
      setNoteSelectedText(text);
    } else if (action === "ask_ai" || action === "explain") {
      setReaderMode("tutor");
      setRightTab("ai");
      sendAiMessage(
        action === "explain" ? `Giải thích dễ hiểu đoạn sau ở trang ${pageNum}: "${text}"` : `Hỏi về nội dung trang ${pageNum}: "${text}"`,
        text
      );
    } else {
      setRightTab("resources");
    }
  };

  const exportNotes = () => {
    const blob = new Blob([JSON.stringify(annotations, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `ghi-chu-${book?.slug || "smartbook"}.json`;
    a.click();
    URL.revokeObjectURL(url);
  };

  const resolveImageUrl = (rawPaths?: string[] | null): string | null => {
    const valid = (rawPaths || []).find(
      (p) => p && !p.toLowerCase().endsWith(".emf") && !p.toLowerCase().endsWith(".wdp")
    );
    if (!valid) return null;
    const tok = getAuthToken();
    const base = valid.startsWith("/") ? valid : `/${valid}`;
    return tok ? `${base}${base.includes("?") ? "&" : "?"}access_token=${encodeURIComponent(tok)}` : base;
  };

  const open3DOverlayFromHotspot = (h: HotspotItem) => {
    const m = h.media_3d;
    const mImages = m?.images || [];
    const matchedFig = pageBundle?.figures?.find(
      (f: any) =>
        (f.figure_code && h.anchor_text.toLowerCase().includes(f.figure_code.toLowerCase())) ||
        (mImages.length > 0 && f.image_paths?.some((p: string) => mImages.includes(p)))
    );
    const glb = m?.glb_url || m?.asset_glb_url || m?.scene_glb_url || matchedFig?.media_3d?.glb_url;
    if (!glb) return;
    const figCodeMatch = h.anchor_text.match(/Hình\s+\d+[\.\-]\d+/i);
    setFigure3DOverlay({
      title: matchedFig?.figure_code
        ? `${matchedFig.figure_code}: ${matchedFig.caption || h.anchor_text}`
        : h.anchor_text,
      subtitle: h.explanation || matchedFig?.caption || undefined,
      sourceRef: h.source_ref || (h.pdf_page_index ? `Trang PDF ${h.pdf_page_index}` : undefined),
      figureCode: matchedFig?.figure_code || (figCodeMatch ? figCodeMatch[0] : undefined),
      simulationSlug: m?.simulation_slug ?? matchedFig?.media_3d?.simulation_slug,
      assetCode: m?.asset_code ?? matchedFig?.media_3d?.asset_code,
      glbUrl: m?.glb_url ?? matchedFig?.media_3d?.glb_url,
      sceneGlbUrl: m?.scene_glb_url ?? matchedFig?.media_3d?.scene_glb_url,
      assetGlbUrl: m?.asset_glb_url ?? matchedFig?.media_3d?.asset_glb_url,
      originalImageUrl: resolveImageUrl(m?.images) || resolveImageUrl(matchedFig?.image_paths),
      bookId: book?.id,
    });
  };

  const open3DOverlayFromFigure = (fig: any) => {
    const m = fig.media_3d;
    if (!m?.glb_url && !m?.asset_glb_url && !m?.scene_glb_url) return;
    setFigure3DOverlay({
      title: `${fig.figure_code || "Hình minh họa"}: ${fig.caption || ""}`.trim(),
      subtitle: fig.caption || undefined,
      sourceRef: `Trang PDF ${fig.pdf_page_index || currentPage}`,
      figureCode: fig.figure_code,
      simulationSlug: m.simulation_slug,
      assetCode: m.asset_code,
      glbUrl: m.glb_url,
      sceneGlbUrl: m.scene_glb_url,
      assetGlbUrl: m.asset_glb_url,
      originalImageUrl: resolveImageUrl(fig.image_paths),
      bookId: book?.id,
    });
  };

  if (authLoading) {
    return <div className="p-8 text-center text-sm text-slate-500">Đang xác thực quyền truy cập giáo trình...</div>;
  }
  if (requiresAuth || (!user && !book)) {
    return <AuthGateCard />;
  }
  if (!book) {
    return <div className="p-8 text-center text-sm text-slate-500">Đang mở giáo trình 3D...</div>;
  }

  const currentChapter = book.chapters.find(
    (c: any) => currentPage >= c.pdf_page_start && currentPage <= c.pdf_page_end
  );
  const filteredGlossary = glossary.filter(
    (g) =>
      !glossaryFilter.trim() ||
      `${g.term_vi} ${g.term_en || ""} ${g.definition_vi}`.toLowerCase().includes(glossaryFilter.toLowerCase())
  );

  return (
    <div className="flex h-[calc(100vh-58px)] flex-col bg-slate-100">
      {/* Clean V3 Sub-header Reader Bar (4 Modes + Primary Tools + Overflow) */}
      <div className="relative flex flex-wrap items-center justify-between gap-2 border-b border-[var(--tlu-border)] bg-[var(--tlu-surface)] px-3 py-1.5 text-xs">
        <div className="flex items-center gap-2 min-w-0">
          <Link to={`/books/${book.id}`} className="inline-flex items-center gap-1 font-semibold text-slate-600 hover:text-[var(--tlu-primary)]">
            <ArrowLeft className="h-3.5 w-3.5" /> <span className="hidden sm:inline">Chi tiết sách</span>
          </Link>
          <span className="text-slate-300">|</span>
          <button
            type="button"
            onClick={() => {
              const next = !leftOpen;
              setLeftOpen(next);
              if (next && typeof window !== "undefined" && window.innerWidth < 1024) {
                setRightOpen(false);
              }
            }}
            title="Mở hoặc ẩn Mục lục & Tìm kiếm"
            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 font-medium text-slate-700 hover:bg-slate-50"
          >
            {leftOpen ? <PanelLeftClose className="h-3.5 w-3.5" /> : <PanelLeftOpen className="h-3.5 w-3.5" />}
            Mục lục
          </button>
          <span className="hidden xl:inline font-bold text-slate-800 truncate max-w-xs">
            {currentChapter ? `Chương ${currentChapter.chapter_number}: ${currentChapter.title}` : book.title}
          </span>
        </div>

        {/* 4 Core Reading Modes */}
        <div className="flex items-center rounded-xl border border-slate-200 bg-slate-100 p-0.5 text-[11px] font-bold">
          {[
            { id: "3d", label: "Sách 3D", icon: BookOpen },
            { id: "focus", label: "Tập trung", icon: FileText },
            { id: "listen", label: "Nghe đọc", icon: Headphones },
            { id: "tutor", label: "Học cùng AI", icon: Bot },
          ].map((m) => {
            const Icon = m.icon;
            const active = readerMode === m.id;
            return (
              <button
                key={m.id}
                type="button"
                onClick={() => {
                  const nextMode = m.id as "3d" | "focus" | "listen" | "tutor";
                  setReaderMode(nextMode);
                  setBookClosed(false);
                  if (nextMode === "focus") {
                    setLeftOpen(false);
                    setRightOpen(false);
                  } else if (nextMode === "listen" || nextMode === "tutor") {
                    if (typeof window !== "undefined" && window.innerWidth < 1024) setLeftOpen(false);
                    setRightOpen(true);
                    setRightTab("ai");
                  }
                }}
                className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 transition ${
                  active ? "bg-[var(--tlu-primary)] text-white shadow-sm" : "text-slate-600 hover:text-slate-900"
                }`}
              >
                <Icon className="h-3.5 w-3.5" />
                <span className="hidden sm:inline">{m.label}</span>
              </button>
            );
          })}
        </div>

        <div className="flex items-center gap-1.5">
          <button
            type="button"
            title="Mở bảng Ghi chú học tập"
            onClick={() => {
              if (typeof window !== "undefined" && window.innerWidth < 1024) setLeftOpen(false);
              setRightOpen(true);
              setRightTab("notes");
            }}
            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 font-medium text-slate-700 hover:bg-slate-50"
          >
            <MessageSquare className="h-3.5 w-3.5 text-sky-700" />
            <span className="hidden md:inline">Ghi chú</span>
          </button>

          <button
            type="button"
            onClick={() => {
              const next = !rightOpen;
              setRightOpen(next);
              if (next && typeof window !== "undefined" && window.innerWidth < 1024) {
                setLeftOpen(false);
              }
            }}
            title="Ẩn/Hiện bảng Học liệu & Trợ giảng"
            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 font-medium text-slate-700 hover:bg-slate-50"
          >
            {rightOpen ? <PanelRightClose className="h-3.5 w-3.5" /> : <PanelRightOpen className="h-3.5 w-3.5" />}
            <span className="hidden sm:inline">Học liệu</span>
          </button>

          {/* Overflow Menu (...) for Secondary Tools */}
          <div className="relative">
            <button
              type="button"
              aria-label="Công cụ mở rộng"
              onClick={() => setMoreMenuOpen(!moreMenuOpen)}
              className="inline-flex items-center justify-center rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-50"
            >
              <MoreHorizontal className="h-4 w-4" />
            </button>
            {moreMenuOpen && (
              <div
                onClick={() => setMoreMenuOpen(false)}
                className="absolute right-0 mt-1.5 w-56 rounded-2xl border border-slate-200 bg-white p-1.5 shadow-xl z-50 space-y-0.5 text-xs"
              >
                <button
                  type="button"
                  onClick={addBookmark}
                  className="flex w-full items-center gap-2 rounded-xl px-3 py-2 font-medium text-slate-700 hover:bg-slate-50"
                >
                  <Bookmark className="h-3.5 w-3.5 text-amber-600" /> Đánh dấu trang này
                </button>
                <button
                  type="button"
                  onClick={() => setBookClosed(!bookClosed)}
                  className="flex w-full items-center gap-2 rounded-xl px-3 py-2 font-medium text-slate-700 hover:bg-slate-50"
                >
                  <BookOpen className="h-3.5 w-3.5 text-sky-700" /> {bookClosed ? "Mở bìa sách 3D" : "Đóng sách (Xem bìa)"}
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setBookClosed(false);
                    setCustomAudioSnippet(null);
                    setAudioOpen(true);
                    setAudioPlayTrigger((t) => t + 1);
                  }}
                  className="flex w-full items-center gap-2 rounded-xl px-3 py-2 font-medium text-slate-700 hover:bg-slate-50"
                >
                  <Headphones className="h-3.5 w-3.5 text-emerald-700" /> Phát Audio MP3 cổ điển
                </button>
                <Link
                  to={`/learning?book=${book.id}&tab=mindmap&chapter=${currentChapter?.chapter_number || 1}`}
                  className="flex w-full items-center gap-2 rounded-xl px-3 py-2 font-medium text-indigo-800 hover:bg-indigo-50"
                >
                  <Network className="h-3.5 w-3.5" /> Sơ đồ tư duy Chương {currentChapter?.chapter_number || 1}
                </Link>
                <Link
                  to={`/learning?book=${book.id}&tab=ai_exam&chapter=${currentChapter?.chapter_number || 1}`}
                  className="flex w-full items-center gap-2 rounded-xl px-3 py-2 font-medium text-emerald-800 hover:bg-emerald-50"
                >
                  <GraduationCap className="h-3.5 w-3.5" /> Luyện tập & Ôn thi Chương {currentChapter?.chapter_number || 1}
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Main 3-Pane Workspace */}
      <div className="relative flex flex-1 min-h-0 overflow-hidden">
        {(leftOpen || rightOpen) && (
          <div
            onClick={() => {
              setLeftOpen(false);
              setRightOpen(false);
            }}
            className="fixed inset-0 z-30 bg-slate-900/40 lg:hidden"
          />
        )}
        {/* LEFT PANE: TOC, Search, Bookmarks (Sidebar on lg+, BottomSheet drawer on mobile) */}
        {leftOpen && (
          <aside className="fixed inset-x-0 bottom-0 z-40 h-[76vh] w-full rounded-t-2xl border-t border-slate-200 bg-white shadow-2xl lg:static lg:h-auto lg:w-72 lg:shrink-0 lg:rounded-none lg:border-t-0 lg:border-r lg:shadow-none flex flex-col min-h-0">
            <div className="flex items-center justify-between border-b border-slate-200 px-3 py-2 lg:hidden">
              <span className="text-xs font-extrabold text-slate-900">Mục lục · Tìm kiếm · Đánh dấu</span>
              <button type="button" onClick={() => setLeftOpen(false)} className="rounded-lg px-2 py-1 text-xs font-bold text-slate-500">Đóng</button>
            </div>
            <div className="grid grid-cols-3 border-b border-slate-200 text-[11px] font-bold">
              {[
                { id: "toc", label: "Mục lục", icon: ListTree },
                { id: "search", label: "Tìm kiếm", icon: Search },
                { id: "bookmarks", label: "Đánh dấu", icon: Bookmark },
              ].map((t) => {
                const Icon = t.icon;
                return (
                  <button
                    key={t.id}
                    type="button"
                    onClick={() => setLeftTab(t.id as any)}
                    className={`flex items-center justify-center gap-1 py-2.5 border-b-2 ${
                      leftTab === t.id ? "border-[#0B4F8A] text-[#0B4F8A] bg-sky-50/50" : "border-transparent text-slate-500"
                    }`}
                  >
                    <Icon className="h-3.5 w-3.5" />
                    {t.label}
                  </button>
                );
              })}
            </div>

            <div className="flex-1 overflow-y-auto p-3 text-xs space-y-3">
              {leftTab === "toc" &&
                book.chapters.map((ch: any) => (
                  <div key={ch.id} className="space-y-1">
                    <button
                      type="button"
                      onClick={() => jumpToPage(ch.pdf_page_start)}
                      className={`w-full text-left rounded-lg px-2.5 py-2 font-bold transition ${
                        currentChapter?.id === ch.id ? "bg-sky-50 text-[#0B4F8A]" : "text-slate-800 hover:bg-slate-50"
                      }`}
                    >
                      <div>Chương {ch.chapter_number}: {ch.title}</div>
                      <div className="text-[10px] font-normal text-slate-400">
                        PDF {ch.pdf_page_start}–{ch.pdf_page_end}
                      </div>
                    </button>
                    <div className="pl-2 space-y-0.5 border-l border-slate-200 ml-2">
                      {ch.sections.map((s: any) => (
                        <button
                          key={s.id}
                          type="button"
                          onClick={() => jumpToPage(s.pdf_page_index)}
                          className="w-full text-left rounded px-2 py-1 text-[11px] text-slate-600 hover:bg-slate-100 flex items-center justify-between gap-1"
                        >
                          <span className="truncate">
                            <span className="font-mono text-slate-400 mr-1">{s.code}</span>
                            {s.title}
                          </span>
                          <span className="text-[10px] text-slate-400 shrink-0">{s.pdf_page_index}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                ))}

              {leftTab === "search" && (
                <div className="space-y-3">
                  <form onSubmit={runSearch} className="flex gap-1.5">
                    <input
                      type="text"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      placeholder="Tìm có dấu hoặc không dấu..."
                      className="flex-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs focus:border-sky-500 focus:outline-none"
                    />
                    <button type="submit" className="rounded-lg bg-[#0B4F8A] px-2.5 py-1.5 font-bold text-white">
                      Tìm
                    </button>
                  </form>
                  <div className="space-y-2">
                    {searchResults.length === 0 ? (
                      <p className="text-[11px] text-slate-400">
                        Nhập từ khóa chuyên ngành (vd: &quot;bấc thấm&quot;, &quot;coc khoan nhoi&quot;, &quot;ống măng séc&quot;).
                      </p>
                    ) : (
                      searchResults.map((r: any, idx: number) => (
                        <button
                          key={idx}
                          type="button"
                          onClick={() => jumpToPage(r.pdf_page_index)}
                          className="w-full text-left rounded-lg border border-slate-200 p-2 hover:bg-sky-50 transition"
                        >
                          <div className="font-bold text-sky-800">Trang PDF {r.pdf_page_index}</div>
                          <div className="text-[11px] text-slate-600 line-clamp-2 mt-0.5">{r.snippet}</div>
                        </button>
                      ))
                    )}
                  </div>
                </div>
              )}

              {leftTab === "bookmarks" && (
                <div className="space-y-2">
                  {bookmarks.length === 0 ? (
                    <p className="text-[11px] text-slate-400">Chưa có trang được đánh dấu.</p>
                  ) : (
                    bookmarks.map((bm) => (
                      <div key={bm.id} className="flex items-center justify-between rounded-lg border border-slate-200 p-2">
                        <button
                          type="button"
                          onClick={() => jumpToPage(bm.pdf_page_index)}
                          className="text-left font-semibold text-sky-800 hover:underline"
                        >
                          {bm.label}
                        </button>
                        <button
                          type="button"
                          onClick={async () => {
                            await apiFetch(`/learning/bookmarks/${bm.id}`, { method: "DELETE" });
                            loadPersonalNotebook();
                          }}
                          className="text-slate-400 hover:text-rose-600"
                        >
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </div>
                    ))
                  )}
                </div>
              )}
            </div>
          </aside>
        )}

        {/* CENTER PANE: Closed 3D Cover OR Interactive 3D FlipBook Reader */}
        <section className="flex-1 min-w-0 flex flex-col min-h-0">
          {bookClosed ? (
            <div className="flex-1 flex flex-col items-center justify-center p-6 bg-gradient-to-b from-slate-200 to-slate-300">
              <div
                onClick={() => setBookClosed(false)}
                className="cursor-pointer group relative h-96 w-72 rounded-r-xl shadow-[18px_24px_45px_rgba(15,23,42,0.38)] transition-transform duration-500 hover:scale-105"
              >
                <div className="absolute -left-4 top-1 bottom-1 w-4 rounded-l bg-gradient-to-r from-[#072B4D] to-[#0B4F8A]" />
                <img
                  src={book.cover_image_url || "/tlu_logo.png"}
                  alt={book.title}
                  className="h-full w-full rounded-r-xl border border-slate-200 object-cover"
                />
                <div className="absolute inset-x-3 bottom-3 rounded-xl bg-white/95 p-3 text-center shadow">
                  <div className="text-xs font-extrabold text-[#0B4F8A]">{book.title}</div>
                  <div className="mt-1 text-[11px] font-semibold text-sky-700">Kích để mở bìa sách 3D →</div>
                </div>
              </div>
            </div>
          ) : (
            <Book3DFlipReader
              bookTitle={book.title}
              pdfUrl={book.version.pdf_url}
              totalPages={book.version.total_pdf_pages}
              currentPage={currentPage}
              printedPageNumber={pageBundle?.page?.printed_page_number}
              onPageChange={(pg) => jumpToPage(pg)}
              hotspotsByPage={hotspotsByPage}
              onSelectHotspot={(h) => {
                setSelectedHotspot(h);
                setRightOpen(true);
                if (typeof window !== "undefined" && window.innerWidth < 1024) setLeftOpen(false);
                setRightTab("resources");
                if (
                  h.hotspot_type === "figure" ||
                  h.hotspot_type === "diagram" ||
                  h.hotspot_type === "image" ||
                  h.hotspot_type === "model_3d" ||
                  h.hotspot_type === "video_blender"
                ) {
                  open3DOverlayFromHotspot(h);
                }
              }}
              onTextAction={handleTextSelectionAction}
              reduceMotion={reduceMotion}
              highlightQuery={highlightQuery}
              externalFocusMode={readerMode === "focus"}
              onReadPageAudio={(pg) => {
                setReaderMode("listen");
                setRightOpen(true);
                setRightTab("ai");
                jumpToPage(pg);
              }}
              isAudioReading={isAudioPlaying}
            />
          )}
          {audioOpen && !bookClosed && (
            <BookAudioPlayer
              bookId={book.id}
              currentPage={currentPage}
              printedPageNumber={pageBundle?.page?.printed_page_number}
              totalPages={book.version.total_pdf_pages}
              onPageChange={(pg) => jumpToPage(pg)}
              playTrigger={audioPlayTrigger}
              customSnippet={customAudioSnippet}
              onClearCustomSnippet={() => setCustomAudioSnippet(null)}
              onPlayingChange={setIsAudioPlaying}
              onClose={() => {
                setAudioOpen(false);
                setIsAudioPlaying(false);
                setCustomAudioSnippet(null);
              }}
            />
          )}
        </section>

        {/* RIGHT PANE: Hotspots/Resources, Context AI, Glossary, Notes */}
        {rightOpen && (
          <aside className="fixed inset-x-0 bottom-0 z-40 h-[78vh] w-full rounded-t-2xl border-t border-slate-200 bg-white shadow-2xl lg:static lg:h-auto lg:w-80 xl:w-96 lg:shrink-0 lg:rounded-none lg:border-t-0 lg:border-l lg:shadow-none flex flex-col min-h-0">
            <div className="flex items-center justify-between border-b border-slate-200 px-3 py-2 lg:hidden">
              <span className="text-xs font-extrabold text-slate-900">Học liệu · Trợ giảng · Thuật ngữ</span>
              <button type="button" onClick={() => setRightOpen(false)} className="rounded-lg px-2 py-1 text-xs font-bold text-slate-500">Đóng</button>
            </div>
            <div className="grid grid-cols-4 border-b border-slate-200 text-[11px] font-bold">
              {[
                { id: "resources", label: "Học liệu", icon: Layers },
                { id: "ai", label: "Trợ lý AI", icon: Bot },
                { id: "glossary", label: "Thuật ngữ", icon: Sparkles },
                { id: "notes", label: "Ghi chú", icon: FileText },
              ].map((t) => {
                const Icon = t.icon;
                return (
                  <button
                    key={t.id}
                    type="button"
                    onClick={() => setRightTab(t.id as any)}
                    className={`flex flex-col items-center gap-0.5 py-2 border-b-2 ${
                      rightTab === t.id ? "border-[#0B4F8A] text-[#0B4F8A] bg-sky-50/50" : "border-transparent text-slate-500"
                    }`}
                  >
                    <Icon className="h-3.5 w-3.5" />
                    <span>{t.label}</span>
                  </button>
                );
              })}
            </div>

            <div className="flex-1 overflow-y-auto p-3.5 text-xs space-y-4">
              {rightTab === "resources" && (
                <>
                  {/* Selected Hotspot Detail */}
                  {selectedHotspot ? (
                    <div className="rounded-xl border border-sky-200 bg-sky-50/70 p-3.5 space-y-2.5">
                      <div className="flex items-center justify-between">
                        <span className="rounded bg-[#0B4F8A] px-2 py-0.5 text-[10px] font-bold text-white uppercase">
                          Hotspot: {selectedHotspot.hotspot_type}
                        </span>
                        <span className="text-[10px] font-semibold text-slate-500">{selectedHotspot.status}</span>
                      </div>
                      <h4 className="font-bold text-slate-900 text-sm">{selectedHotspot.anchor_text}</h4>
                      {selectedHotspot.explanation && (
                        <p className="text-slate-700 leading-relaxed">{selectedHotspot.explanation}</p>
                      )}
                      {selectedHotspot.source_ref && (
                        <div className="text-[11px] text-slate-500">Nguồn: {selectedHotspot.source_ref}</div>
                      )}
                      {selectedHotspot.hotspot_type === "review_question" && (
                        <Link
                          to={`/learning?book=${book.id}`}
                          className="inline-flex items-center gap-1 rounded-lg bg-amber-600 px-3 py-1.5 font-bold text-white"
                        >
                          Mở hệ thống gợi ý 3 cấp & Tự trả lời <ChevronRight className="h-3.5 w-3.5" />
                        </Link>
                      )}
                      {(selectedHotspot.media_3d?.glb_url ||
                        selectedHotspot.media_3d?.asset_glb_url ||
                        selectedHotspot.media_3d?.scene_glb_url) && (
                        <button
                          type="button"
                          onClick={() => open3DOverlayFromHotspot(selectedHotspot)}
                          className="inline-flex w-full items-center justify-center gap-1.5 rounded-lg bg-gradient-to-r from-emerald-600 to-teal-600 px-3 py-2 font-bold text-white shadow hover:brightness-110"
                        >
                          <Box className="h-3.5 w-3.5" /> Bật mô hình 3D nền trong suốt (Xoay 360°)
                        </button>
                      )}
                      {(selectedHotspot.hotspot_type === "model_3d" || selectedHotspot.hotspot_type === "video_blender") && (
                        <Link
                          to={`/lab?book=${book.id}`}
                          className="inline-flex items-center gap-1 rounded-lg bg-indigo-700 px-3 py-1.5 font-bold text-white"
                        >
                          Mở mô hình 3D / Mô phỏng tương tác <ChevronRight className="h-3.5 w-3.5" />
                        </Link>
                      )}
                    </div>
                  ) : (
                    <div className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-slate-600">
                      Kích vào điểm hotspot màu trên trang PDF để xem nhanh giải thích, mô hình 3D hoặc công thức tương ứng.
                    </div>
                  )}

                  {/* Page Linked Resources */}
                  {pageBundle?.resources?.length > 0 && (
                    <div className="space-y-2">
                      <div className="font-extrabold text-slate-800">Học liệu đính kèm trang {currentPage}</div>
                      {pageBundle.resources.map((r: ResourceItem) => (
                        <div key={r.id} className="rounded-xl border border-slate-200 p-3 space-y-1.5">
                          <div className="flex items-center justify-between gap-2">
                            <span className="font-bold text-slate-900">{r.title}</span>
                            {r.is_ai_generated && (
                              <span className="rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-bold text-amber-800">
                                {r.ai_label || "Nội dung bổ sung"}
                              </span>
                            )}
                          </div>
                          <p className="text-slate-600">{r.description}</p>
                          {r.media_url && r.media_url.endsWith(".mp4") && (
                            <video controls className="w-full rounded-lg border border-slate-200 mt-1">
                              <source src={withMediaToken(r.media_url)} type="video/mp4" />
                            </video>
                          )}
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Equations on this Page -> Calculator Plugin link */}
                  {pageBundle?.equations?.length > 0 && (
                    <div className="space-y-2">
                      <div className="font-extrabold text-slate-800">Công thức nguyên bản trang {currentPage}</div>
                      {pageBundle.equations.map((eq: any) => (
                        <div key={eq.id} className="rounded-xl border border-rose-200 bg-rose-50/50 p-3 space-y-1.5">
                          <div className="font-bold text-rose-900">{eq.equation_number}</div>
                          <div className="font-mono text-[11px] bg-white p-1.5 rounded border border-rose-100 overflow-x-auto text-slate-700">
                            {eq.expression_latex || eq.context_text || `Công thức ${eq.equation_number} trên trang gốc`}
                          </div>
                          {eq.calculation_module_id && (
                            <Link
                              to={`/lab?calc=${eq.calculation_module_id}`}
                              className="inline-flex items-center gap-1 rounded-md bg-rose-700 px-2.5 py-1 text-[11px] font-bold text-white"
                            >
                              <Calculator className="h-3 w-3" /> Giải thích ký hiệu & Bộ tính kiểm chứng
                            </Link>
                          )}
                        </div>
                      ))}
                    </div>
                  )}

                  {/* Original Figures on this Page */}
                  {pageBundle?.figures?.length > 0 && (
                    <div className="space-y-2">
                      <div className="font-extrabold text-slate-800">Hình ảnh nguyên bản trang {currentPage}</div>
                      {pageBundle.figures.map((fig: any) => {
                        const imgSrc = resolveImageUrl(fig.image_paths);
                        const has3D = Boolean(
                          fig.media_3d?.glb_url || fig.media_3d?.asset_glb_url || fig.media_3d?.scene_glb_url
                        );
                        return (
                          <div
                            key={fig.id}
                            className="rounded-xl border border-slate-200 bg-white p-2.5 space-y-1.5 shadow-sm hover:border-emerald-300 transition"
                          >
                            <div className="flex items-center justify-between gap-2">
                              <div className="font-bold text-emerald-800">{fig.figure_code}</div>
                              {has3D && (
                                <button
                                  type="button"
                                  onClick={() => open3DOverlayFromFigure(fig)}
                                  className="inline-flex items-center gap-1 rounded-full bg-gradient-to-r from-emerald-600 to-teal-600 px-2.5 py-0.5 text-[10px] font-bold text-white shadow hover:brightness-110"
                                >
                                  <Box className="h-3 w-3" /> 3D ↻ Xoay
                                </button>
                              )}
                            </div>
                            <div className="text-slate-600">{fig.caption}</div>
                            {imgSrc ? (
                              <button
                                type="button"
                                onClick={() => has3D && open3DOverlayFromFigure(fig)}
                                title={has3D ? "Bấm vào hình để bật mô hình 3D nền trong suốt" : fig.caption}
                                className={`group relative block w-full overflow-hidden rounded border border-slate-100 mt-1 ${
                                  has3D ? "cursor-pointer hover:ring-2 hover:ring-emerald-400" : ""
                                }`}
                              >
                                <img src={imgSrc} alt={fig.caption} className="w-full rounded object-contain" />
                                {has3D && (
                                  <span className="absolute bottom-1.5 right-1.5 rounded-full bg-slate-950/75 px-2 py-0.5 text-[10px] font-bold text-emerald-300 backdrop-blur group-hover:bg-emerald-700 group-hover:text-white transition">
                                    Nhấp xem 3D 360°
                                  </span>
                                )}
                              </button>
                            ) : (
                              has3D && (
                                <button
                                  type="button"
                                  onClick={() => open3DOverlayFromFigure(fig)}
                                  className="w-full rounded-lg border border-dashed border-emerald-300 bg-emerald-50/70 py-2 text-[11px] font-semibold text-emerald-800 hover:bg-emerald-100"
                                >
                                  <Sparkles className="mr-1 inline h-3.5 w-3.5" /> Bật mô hình 3D nền trong suốt
                                </button>
                              )
                            )}
                          </div>
                        );
                      })}
                    </div>
                  )}
                </>
              )}

              {rightTab === "ai" && (
                <ReaderTutorPanel
                  mode={readerMode === "listen" ? "listen" : "tutor"}
                  bookId={book.id}
                  bookVersionId={book.version.id}
                  currentPage={currentPage}
                  printedPageNumber={pageBundle?.page?.printed_page_number}
                  chapterNumber={currentChapter?.chapter_number}
                  totalPages={book.version.total_pdf_pages}
                  pageTextSnippet={pageBundle?.page?.text_content}
                  aiModeLabel={branding.ai_mode}
                  aiMessages={aiMessages}
                  aiLoading={aiLoading}
                  onSendQuery={sendAiMessage}
                  onJumpToPage={jumpToPage}
                  pendingSnippetToRead={pendingTutorSnippet}
                  onClearPendingSnippet={() => setPendingTutorSnippet(null)}
                  onTriggerPage3D={
                    pageBundle?.figures?.some(
                      (f: any) => f.media_3d?.glb_url || f.media_3d?.asset_glb_url || f.media_3d?.scene_glb_url
                    )
                      ? () => {
                          const fig3d = pageBundle.figures.find(
                            (f: any) => f.media_3d?.glb_url || f.media_3d?.asset_glb_url || f.media_3d?.scene_glb_url
                          );
                          if (fig3d) open3DOverlayFromFigure(fig3d);
                        }
                      : undefined
                  }
                />
              )}

              {rightTab === "glossary" && (
                <div className="space-y-2.5">
                  <input
                    type="text"
                    value={glossaryFilter}
                    onChange={(e) => setGlossaryFilter(e.target.value)}
                    placeholder="Lọc thuật ngữ tiếng Việt / English..."
                    className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs"
                  />
                  {filteredGlossary.map((g) => (
                    <div key={g.id} className="rounded-xl border border-slate-200 p-2.5 space-y-1">
                      <div className="font-bold text-slate-900">
                        {g.term_vi} {g.term_en && <span className="font-normal text-sky-700">({g.term_en})</span>}
                      </div>
                      <p className="text-slate-600">{g.definition_vi}</p>
                      {g.pdf_page_index && (
                        <button
                          type="button"
                          onClick={() => jumpToPage(g.pdf_page_index)}
                          className="text-[11px] font-semibold text-sky-700 hover:underline"
                        >
                          Xem tại trang PDF {g.pdf_page_index} →
                        </button>
                      )}
                    </div>
                  ))}
                </div>
              )}

              {rightTab === "notes" && (
                <div className="space-y-3">
                  <form onSubmit={saveNote} className="space-y-2 rounded-xl border border-slate-200 bg-slate-50 p-3">
                    <div className="font-bold text-slate-800">Thêm ghi chú tại Trang PDF {currentPage}</div>
                    {noteSelectedText && (
                      <div className="rounded bg-amber-100 p-1.5 text-[11px] italic text-amber-900">
                        &quot;{noteSelectedText}&quot;
                      </div>
                    )}
                    <textarea
                      rows={3}
                      value={noteInput}
                      onChange={(e) => setNoteInput(e.target.value)}
                      placeholder="Nhập ghi chú học tập gắn với vị trí trang hiện tại..."
                      className="w-full rounded-lg border border-slate-200 bg-white p-2 text-xs"
                    />
                    <div className="flex items-center justify-between">
                      <button
                        type="submit"
                        className="inline-flex items-center gap-1 rounded-lg bg-[#0B4F8A] px-3 py-1.5 font-bold text-white"
                      >
                        <MessageSquare className="h-3.5 w-3.5" /> Lưu ghi chú
                      </button>
                      <button
                        type="button"
                        onClick={exportNotes}
                        className="inline-flex items-center gap-1 text-[11px] font-semibold text-slate-600 hover:text-sky-700"
                      >
                        <Download className="h-3.5 w-3.5" /> Xuất ghi chú
                      </button>
                    </div>
                  </form>

                  <div className="space-y-2">
                    {annotations.map((ann) => (
                      <div key={ann.id} className="rounded-xl border border-slate-200 p-2.5 space-y-1">
                        <div className="flex items-center justify-between">
                          <button
                            type="button"
                            onClick={() => jumpToPage(ann.pdf_page_index)}
                            className="font-bold text-sky-800 hover:underline"
                          >
                            Trang PDF {ann.pdf_page_index}
                          </button>
                          {user && !String(ann.id).startsWith("local-") && (
                            <button
                              type="button"
                              onClick={async () => {
                                await apiFetch(`/learning/annotations/${ann.id}`, { method: "DELETE" });
                                loadPersonalNotebook();
                              }}
                              className="text-slate-400 hover:text-rose-600"
                            >
                              <Trash2 className="h-3.5 w-3.5" />
                            </button>
                          )}
                        </div>
                        {ann.selected_text && (
                          <div className="bg-amber-50 p-1 rounded text-[11px] italic">&quot;{ann.selected_text}&quot;</div>
                        )}
                        <p className="text-slate-700">{ann.note_text}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </aside>
        )}
      </div>

      {figure3DOverlay && (
        <Transparent3DFigureOverlay target={figure3DOverlay} onClose={() => setFigure3DOverlay(null)} />
      )}
    </div>
  );
};
