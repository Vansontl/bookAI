import React from "react";
import { useNavigate } from "react-router-dom";
import { BookOpen, Lock, Unlock } from "lucide-react";
import type { BookSummary } from "../types";
import { useApp } from "../context/AppContext";

export const Book3DCoverCard: React.FC<{ book: BookSummary; viewMode?: "shelf" | "list" }> = ({
  book,
  viewMode = "shelf",
}) => {
  const { user, openAuthModal, workspaceMode } = useApp();
  const showTechStats = workspaceMode !== "student";
  const navigate = useNavigate();

  const pages = book.current_version?.total_pdf_pages || 0;
  const chapters = book.current_version?.total_chapters || 0;
  const pct = book.reading_progress?.completion_pct || 0;
  const isLocked = !user && book.access_scope !== "public";

  const goProtected = (targetPath: string) => {
    if (isLocked) {
      openAuthModal(targetPath);
    } else {
      navigate(targetPath);
    }
  };

  if (viewMode === "list") {
    return (
      <div className="flex flex-col sm:flex-row gap-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm hover:shadow-md transition">
        <button type="button" onClick={() => goProtected(`/books/${book.id}`)} className="shrink-0 relative text-left">
          <img
            src={book.cover_image_url || "/tlu_logo.png"}
            alt={book.title}
            className="h-36 w-28 rounded-md border border-slate-200 object-cover shadow"
          />
          {isLocked && (
            <span className="absolute top-1.5 right-1.5 rounded-full bg-slate-900/85 p-1 text-amber-300 shadow">
              <Lock className="h-3 w-3" />
            </span>
          )}
        </button>
        <div className="flex-1 min-w-0">
          <div className="flex flex-wrap items-center gap-2 mb-1">
            <span className="rounded-full bg-sky-100 px-2.5 py-0.5 text-[11px] font-semibold text-sky-800">
              {book.domain}
            </span>
            <span className="text-xs text-slate-500">{book.current_version?.version_label}</span>
            {isLocked ? (
              <span className="inline-flex items-center gap-1 rounded-full bg-amber-100 px-2 py-0.5 text-[10px] font-bold text-amber-900">
                <Lock className="h-2.5 w-2.5" /> Yêu cầu đăng nhập
              </span>
            ) : (
              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-50 px-2 py-0.5 text-[10px] font-bold text-emerald-700">
                <Unlock className="h-2.5 w-2.5" /> Đã mở khóa đọc
              </span>
            )}
            {!book.cover_is_official && (
              <span className="rounded bg-slate-100 px-2 py-0.5 text-[10px] font-semibold text-slate-600">
                Bìa tạm học tập
              </span>
            )}
          </div>
          <button
            type="button"
            onClick={() => goProtected(`/books/${book.id}`)}
            className="text-left text-base font-bold text-slate-900 hover:text-sky-700"
          >
            {book.title}
          </button>
          <p className="mt-1 text-xs text-slate-600 line-clamp-2">{book.description}</p>
          <div className="mt-2 flex flex-wrap gap-3 text-xs text-slate-500">
            <span>{chapters} chương</span>
            <span>{pages} trang</span>
            {showTechStats && (
              <>
                <span>{book.stats.hotspots} hotspot</span>
                <span>{book.stats.simulations} mô phỏng 3D</span>
              </>
            )}
          </div>
        </div>
        <div className="flex sm:flex-col justify-end gap-2 shrink-0">
          <button
            type="button"
            onClick={() => goProtected(`/books/${book.id}/read`)}
            className="inline-flex items-center justify-center gap-1.5 rounded-lg bg-[#0B4F8A] px-3.5 py-2 text-xs font-semibold text-white hover:bg-sky-800"
          >
            {isLocked ? <Lock className="h-3.5 w-3.5" /> : <BookOpen className="h-3.5 w-3.5" />}
            {isLocked
              ? "Đăng nhập để mở sách"
              : pct > 0
              ? `Đọc tiếp (tr. ${book.reading_progress.last_pdf_page})`
              : "Mở sách 3D"}
          </button>
          <button
            type="button"
            onClick={() => goProtected(`/books/${book.id}`)}
            className="inline-flex items-center justify-center gap-1 rounded-lg border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            Giới thiệu & Mục lục
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="group flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm hover:shadow-xl transition">
      <button
        type="button"
        onClick={() => goProtected(`/books/${book.id}`)}
        className="book-3d-stage mx-auto mb-5 block text-left"
      >
        <div className="book-3d-card relative h-64 w-44 rounded-r-md shadow-[10px_14px_24px_rgba(15,23,42,0.22)]">
          <div className="absolute -left-2.5 top-0.5 bottom-0.5 w-3 rounded-l bg-gradient-to-r from-[#072B4D] to-[#0B4F8A]" />
          <div className="absolute top-1 bottom-1 -right-2 w-2 rounded-r bg-gradient-to-r from-slate-200 via-white to-slate-300 border-y border-r border-slate-300" />
          <img
            src={book.cover_image_url || "/tlu_logo.png"}
            alt={book.title}
            className="h-full w-full rounded-r-md border border-slate-200 object-cover"
          />
          {isLocked && (
            <span className="absolute top-2 right-2 inline-flex items-center gap-1 rounded-full bg-slate-900/85 px-2 py-0.5 text-[10px] font-bold text-amber-300 shadow">
              <Lock className="h-2.5 w-2.5" /> Khóa khách
            </span>
          )}
          {!book.cover_is_official && (
            <span className="absolute bottom-2 left-2 right-2 rounded bg-amber-50/95 px-1.5 py-0.5 text-center text-[9px] font-bold text-amber-900 border border-amber-300">
              BÌA TẠM HỌC TẬP
            </span>
          )}
        </div>
      </button>

      <div className="flex-1 flex flex-col">
        <div className="flex items-center justify-between gap-2 mb-1.5">
          <span className="rounded-full bg-sky-50 px-2.5 py-0.5 text-[11px] font-semibold text-sky-800 border border-sky-200">
            {book.courses[0]?.code || book.domain}
          </span>
          {isLocked ? (
            <span className="inline-flex items-center gap-1 text-[10px] font-bold text-amber-700">
              <Lock className="h-3 w-3" /> Cần đăng nhập
            </span>
          ) : (
            <span className="text-[11px] text-slate-400">{book.current_version?.version_label}</span>
          )}
        </div>

        <button
          type="button"
          onClick={() => goProtected(`/books/${book.id}`)}
          className="text-left text-base font-bold text-slate-900 group-hover:text-sky-700 leading-snug"
        >
          {book.title}
        </button>
        <div className="mt-1 text-xs text-slate-500">{book.authors.join(", ")}</div>

        <div className={`mt-3 grid ${showTechStats ? "grid-cols-3" : "grid-cols-2"} gap-1.5 rounded-lg bg-[var(--tlu-surface-muted)] p-2 text-center text-[11px] text-[var(--tlu-text-muted)]`}>
          <div>
            <div className="font-bold text-[var(--tlu-text)]">{chapters}</div>
            <div>Chương</div>
          </div>
          <div>
            <div className="font-bold text-[var(--tlu-text)]">{pages}</div>
            <div>Trang</div>
          </div>
          {showTechStats && (
            <div>
              <div className="font-bold text-[var(--tlu-primary)]">{book.stats.hotspots + book.stats.simulations}</div>
              <div>Học liệu</div>
            </div>
          )}
        </div>

        {user && pct > 0 && (
          <div className="mt-3">
            <div className="flex justify-between text-[11px] text-slate-500 mb-1">
              <span>Tiến độ đọc</span>
              <span className="font-bold text-sky-800">{pct}%</span>
            </div>
            <div className="h-1.5 w-full rounded-full bg-slate-100 overflow-hidden">
              <div className="h-full bg-[#0B4F8A]" style={{ width: `${pct}%` }} />
            </div>
          </div>
        )}

        <div className="mt-4 pt-2 flex gap-2">
          <button
            type="button"
            onClick={() => goProtected(`/books/${book.id}/read`)}
            className="flex-1 inline-flex items-center justify-center gap-1.5 rounded-xl bg-[#0B4F8A] px-3 py-2 text-xs font-bold text-white shadow-xs hover:bg-sky-800 transition"
          >
            {isLocked ? <Lock className="h-3.5 w-3.5" /> : <BookOpen className="h-3.5 w-3.5" />}
            {isLocked
              ? "Đăng nhập để mở sách"
              : pct > 0
              ? `Đọc tiếp (tr. ${book.reading_progress.last_pdf_page})`
              : "Mở sách 3D"}
          </button>
          <button
            type="button"
            onClick={() => goProtected(`/books/${book.id}`)}
            className="rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            Mục lục
          </button>
        </div>
      </div>
    </div>
  );
};
