import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  BookOpen,
  Boxes,
  GraduationCap,
  Grid,
  List,
  Lock,
  Search,
  Wrench,
} from "lucide-react";
import { apiFetch } from "../lib/api";
import { useApp } from "../context/AppContext";
import type { BookSummary } from "../types";
import { Book3DCoverCard } from "../components/Book3DCoverCard";

export const LibraryPage: React.FC = () => {
  const { branding, user, openAuthModal } = useApp();
  const navigate = useNavigate();
  const [books, setBooks] = useState<BookSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState("");
  const [group, setGroup] = useState<string>("all");
  const [domainFilter, setDomainFilter] = useState<string>("");
  const [viewMode, setViewMode] = useState<"shelf" | "list">("shelf");

  useEffect(() => {
    let active = true;
    const load = async () => {
      setLoading(true);
      try {
        const params = new URLSearchParams();
        if (query.trim()) params.set("q", query.trim());
        if (group !== "all" && group !== "recent") params.set("group", group);
        if (domainFilter) params.set("domain", domainFilter);
        const bRes = await apiFetch<{ items: BookSummary[] }>(`/books?${params.toString()}`);
        if (active) {
          setBooks(bRes.items);
        }
      } catch (e) {
        console.error(e);
      } finally {
        if (active) setLoading(false);
      }
    };
    load();
    return () => {
      active = false;
    };
  }, [query, group, domainFilter, user]);

  const flagship = books.find((b) => b.slug === "cong-nghe-xu-ly-nen-mong") || books[0];

  return (
    <div className="min-h-screen bg-slate-50">
      {/* University Hero Banner — Streamlined & Focused */}
      <section
        className="border-b border-sky-900/15 text-white"
        style={{
          background: `linear-gradient(135deg, ${branding.primary_color || "#0B4F8A"} 0%, ${branding.secondary_color || "#1E3A5F"} 100%)`,
        }}
      >
        <div className="mx-auto max-w-7xl px-4 py-7 md:py-9">
          <div className="max-w-3xl space-y-3.5">
            <div className="inline-flex items-center gap-2 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold backdrop-blur">
              <img
                src={branding.logo_url || "/tlu_logo.png"}
                alt={branding.institution}
                className="h-5 w-5 rounded-full bg-white object-contain"
              />
              <span>{branding.institution}</span>
            </div>
            <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight leading-tight">
              {branding.platform_name}
            </h1>
            <p className="text-sm sm:text-base text-sky-100">
              {branding.platform_subtitle}.{" "}
              <span className="font-semibold text-white">{branding.slogan}</span>
            </p>

            {/* Primary Actions */}
            {flagship && (
              <div className="flex flex-wrap gap-2.5 pt-1">
                <button
                  type="button"
                  onClick={() => {
                    const dest = `/books/${flagship.id}/read`;
                    if (!user && flagship.access_scope !== "public") openAuthModal(dest);
                    else navigate(dest);
                  }}
                  className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-2.5 text-xs sm:text-sm font-bold text-[#0B4F8A] shadow hover:bg-sky-50"
                >
                  {!user && flagship.access_scope !== "public" ? (
                    <Lock className="h-4 w-4 text-amber-600" />
                  ) : (
                    <BookOpen className="h-4 w-4" />
                  )}
                  {!user && flagship.access_scope !== "public"
                    ? "Đăng nhập để mở sách 3D"
                    : flagship.reading_progress.completion_pct > 0
                    ? `Đọc tiếp từ trang ${flagship.reading_progress.last_pdf_page}`
                    : "Mở sách 3D"}
                </button>
                <Link
                  to="/lab"
                  className="inline-flex items-center gap-2 rounded-xl bg-sky-600/85 px-4 py-2.5 text-xs sm:text-sm font-semibold text-white ring-1 ring-white/25 hover:bg-sky-500"
                >
                  <Boxes className="h-4 w-4" />
                  Phòng mô phỏng 3D
                </Link>
                <Link
                  to="/equipment"
                  className="inline-flex items-center gap-2 rounded-xl bg-amber-400 px-4 py-2.5 text-xs sm:text-sm font-bold text-slate-950 shadow hover:bg-amber-300"
                >
                  <Wrench className="h-4 w-4" />
                  Máy móc 3D
                </Link>
                <button
                  type="button"
                  onClick={() => {
                    const dest = `/learning?book=${flagship.id}&tab=ai_exam`;
                    if (!user) openAuthModal(dest);
                    else navigate(dest);
                  }}
                  className="inline-flex items-center gap-2 rounded-xl bg-white/10 px-4 py-2.5 text-xs sm:text-sm font-semibold text-white ring-1 ring-white/25 hover:bg-white/20"
                >
                  <GraduationCap className="h-4 w-4" />
                  Ôn thi & Sơ đồ tư duy
                </button>
              </div>
            )}
          </div>
        </div>
      </section>

      {/* Search & Filter Toolbar */}
      <main className="mx-auto max-w-7xl px-4 py-8 space-y-8">
        <div className="flex flex-col md:flex-row gap-3 items-stretch md:items-center justify-between rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Tìm kiếm giáo trình theo tên, tác giả, từ khóa hoặc học phần..."
              className="w-full rounded-xl border border-slate-200 pl-9 pr-4 py-2 text-sm focus:border-sky-500 focus:outline-none"
            />
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {[
              { id: "all", label: "Tất cả giáo trình" },
              { id: "reading", label: "Đang học" },
              { id: "completed", label: "Đã đọc" },
            ].map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setGroup(tab.id)}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                  group === tab.id ? "bg-[#0B4F8A] text-white" : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                {tab.label}
              </button>
            ))}

            <select
              value={domainFilter}
              onChange={(e) => setDomainFilter(e.target.value)}
              aria-label="Lọc theo lĩnh vực"
              className="rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-medium text-slate-700"
            >
              <option value="">Tất cả ngành đào tạo</option>
              <option value="geotechnical_foundation">Kỹ thuật xây dựng / Nền móng</option>
              <option value="hydraulics">Thủy lợi</option>
              <option value="law">Pháp luật & An toàn xây dựng</option>
              <option value="economics">Kinh tế & Quản lý</option>
              <option value="it">Công nghệ thông tin</option>
              <option value="generic_textbook">Đa ngành khác</option>
            </select>

            <div className="inline-flex rounded-lg border border-slate-200 p-0.5 bg-slate-50">
              <button
                type="button"
                onClick={() => setViewMode("shelf")}
                aria-label="Hiển thị dạng kệ sách 3D"
                className={`rounded-md p-1.5 ${viewMode === "shelf" ? "bg-white shadow text-sky-800" : "text-slate-500"}`}
              >
                <Grid className="h-4 w-4" />
              </button>
              <button
                type="button"
                onClick={() => setViewMode("list")}
                aria-label="Hiển thị dạng danh sách"
                className={`rounded-md p-1.5 ${viewMode === "list" ? "bg-white shadow text-sky-800" : "text-slate-500"}`}
              >
                <List className="h-4 w-4" />
              </button>
            </div>
          </div>
        </div>

        {/* Textbook Shelf / List */}
        <section>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-extrabold text-slate-900">
              Thư viện Giáo trình Số ({books.length})
            </h2>
            <Link to="/studio" className="text-xs font-semibold text-sky-700 hover:underline">
              + Nhập giáo trình mới trong Author Studio
            </Link>
          </div>

          {loading ? (
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {[1, 2].map((i) => (
                <div key={i} className="h-80 animate-pulse rounded-2xl bg-slate-200" />
              ))}
            </div>
          ) : books.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-sm text-slate-500">
              Không tìm thấy giáo trình phù hợp với bộ lọc hiện tại.
            </div>
          ) : viewMode === "shelf" ? (
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {books.map((book) => (
                <Book3DCoverCard key={book.id} book={book} viewMode="shelf" />
              ))}
            </div>
          ) : (
            <div className="space-y-4">
              {books.map((book) => (
                <Book3DCoverCard key={book.id} book={book} viewMode="list" />
              ))}
            </div>
          )}
        </section>
      </main>

      {/* Platform Footer */}
      <footer className="border-t border-slate-200 bg-white py-6 text-center text-xs text-slate-500">
        <div className="mx-auto max-w-7xl px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
          <div>
            <strong>{branding.platform_name}</strong> — {branding.institution}
          </div>
          <div>
            Nhóm phát triển: <strong>{branding.development_team}</strong> • GV hướng dẫn:{" "}
            <strong>{branding.advisors}</strong>
          </div>
        </div>
      </footer>
    </div>
  );
};
