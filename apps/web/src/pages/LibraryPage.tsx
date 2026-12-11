import React, { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import {
  BookOpen,
  Bot,
  Boxes,
  GraduationCap,
  Grid,
  List,
  Lock,
  Sparkles,
} from "lucide-react";
import { apiFetch } from "../lib/api";
import { useApp } from "../context/AppContext";
import type { BookSummary } from "../types";
import { BookCard, Button, Card, EmptyState, LoadingState, Progress, SearchBox } from "../components/ui";

export const LibraryPage: React.FC = () => {
  const { branding, user, openAuthModal, workspaceMode, tutorEnabled } = useApp();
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
        if (active) setBooks(bRes.items);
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
  const isLockedFlagship = Boolean(flagship && !user && flagship.access_scope !== "public");
  const showTutorGreeting = tutorEnabled && workspaceMode === "student";

  const openProtected = (dest: string) => {
    if (!user && flagship && flagship.access_scope !== "public") openAuthModal(dest);
    else navigate(dest);
  };

  return (
    <div className="min-h-screen overflow-x-hidden bg-[var(--tlu-bg)]">
      <main className="mx-auto max-w-7xl px-4 py-6 sm:py-8 space-y-8">
        {/* Clean Academic Greeting + Active Study Card */}
        <section className="grid gap-5 lg:grid-cols-12 items-stretch">
          <Card className={`${showTutorGreeting ? "lg:col-span-8" : "lg:col-span-12"} p-6 sm:p-7 flex flex-col justify-between`}>
            <div className="space-y-3">
              <div className="flex flex-wrap items-center gap-2.5">
                <img
                  src={branding.logo_url || "/tlu_logo.png"}
                  alt={branding.institution}
                  className="h-8 w-8 rounded-full border border-[var(--tlu-border)] bg-white object-contain p-0.5"
                />
                <span className="text-xs font-bold uppercase tracking-wider text-[var(--tlu-primary)]">
                  {branding.institution}
                </span>
                <span className="rounded-full bg-red-50 px-2.5 py-0.5 text-[10px] font-bold text-[var(--tlu-red)] border border-red-100">
                  V3.0 Smart Learning
                </span>
              </div>

              <h1 className="text-xl sm:text-2xl font-extrabold text-[var(--tlu-text)] leading-snug">
                {user
                  ? `Chào ${user.full_name}, tiếp tục hành trình học tập của bạn`
                  : `${branding.platform_name} — Học liệu số trực quan Trường Đại học Thủy lợi`}
              </h1>
              <p className="text-xs sm:text-sm text-[var(--tlu-text-muted)] max-w-2xl">
                {branding.slogan} Chọn giáo trình bên dưới hoặc truy cập nhanh bài học, mô phỏng 3D và ôn tập.
              </p>
            </div>

            {flagship && (
              <div className="mt-5 rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface-muted)]/55 p-4 sm:p-5 flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between">
                <div className="space-y-2 flex-1 min-w-0">
                  <div className="text-[11px] font-bold uppercase tracking-wider text-[var(--tlu-primary)]">
                    Giáo trình trọng tâm
                  </div>
                  <div className="text-base font-extrabold text-[var(--tlu-text)] truncate">{flagship.title}</div>
                  {user && (
                    <Progress
                      value={flagship.reading_progress?.completion_pct || 0}
                      label={`Trang gần nhất: ${flagship.reading_progress?.last_pdf_page || 1} / ${flagship.current_version?.total_pdf_pages || 0}`}
                    />
                  )}
                  <div className="flex flex-wrap gap-2 pt-1">
                    <Button
                      size="md"
                      onClick={() => openProtected(`/books/${flagship.id}/read`)}
                    >
                      {isLockedFlagship ? <Lock className="h-4 w-4" /> : <BookOpen className="h-4 w-4" />}
                      {isLockedFlagship
                        ? "Đăng nhập để mở sách"
                        : flagship.reading_progress?.completion_pct > 0
                        ? `Đọc tiếp (tr. ${flagship.reading_progress.last_pdf_page})`
                        : "Mở sách 3D"}
                    </Button>
                    <Button
                      size="md"
                      variant="outline"
                      onClick={() => openProtected(`/books/${flagship.id}/read?mode=tutor`)}
                    >
                      <Bot className="h-4 w-4 text-[var(--tlu-primary)]" />
                      Học cùng AI
                    </Button>
                    <Link to="/classroom">
                      <Button size="md" variant="outline">
                        <Sparkles className="h-4 w-4 text-[var(--tlu-primary)]" />
                        Lớp học 3D
                      </Button>
                    </Link>
                    <Link to="/lab">
                      <Button size="md" variant="outline">
                        <Boxes className="h-4 w-4 text-[var(--tlu-primary)]" />
                        Khám phá mô hình 3D
                      </Button>
                    </Link>
                    <Button
                      size="md"
                      variant="outline"
                      onClick={() => openProtected(`/learning?book=${flagship.id}&tab=review`)}
                    >
                      <GraduationCap className="h-4 w-4 text-[var(--tlu-primary)]" />
                      Ôn tập
                    </Button>
                  </div>
                </div>
              </div>
            )}
          </Card>

          {/* Optional TLU AI Tutor Welcome Card (Never auto-plays sound) */}
          {showTutorGreeting && (
            <Card className="lg:col-span-4 p-4 flex flex-col justify-between gap-3">
              <div className="flex items-center justify-between">
                <span className="inline-flex items-center gap-1 rounded-full bg-sky-50 px-2.5 py-0.5 text-[11px] font-bold text-[var(--tlu-primary)] border border-sky-200">
                  <Sparkles className="h-3 w-3" /> Trợ giảng AI TLU
                </span>
                <span className="text-[10px] font-semibold text-[var(--tlu-text-muted)]">Minh Anh</span>
              </div>
              <div className="relative overflow-hidden rounded-xl border border-[var(--tlu-border)] bg-slate-900 aspect-video">
                <img
                  src="/storage/avatars/tlu_nu_sinh_v1/avatar_portrait.png"
                  alt="Minh Anh - Trợ giảng AI TLU"
                  className="h-full w-full object-cover object-[center_20%]"
                />
              </div>
              <p className="text-xs text-[var(--tlu-text-muted)] leading-relaxed">
                Xin chào! Tôi là <strong>Minh Anh</strong>. Hãy mở giáo trình để nghe đọc từng đoạn, xem bài giảng 3D đồng bộ hoặc luyện vấn đáp ôn thi cùng tôi.
              </p>
              <Button
                variant="outline"
                size="sm"
                className="w-full"
                onClick={() => openProtected(flagship ? `/books/${flagship.id}/read?mode=tutor` : "/learning?tab=ai_exam")}
              >
                Bắt đầu học cùng Trợ giảng AI
              </Button>
            </Card>
          )}
        </section>

        {/* Scalable Textbook Library Search & Shelf */}
        <section className="space-y-5">
          <div className="flex flex-col md:flex-row gap-3 items-stretch md:items-center justify-between rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-3.5 shadow-xs">
            <SearchBox
              value={query}
              onChange={setQuery}
              placeholder="Tìm giáo trình theo tên, tác giả, học phần hoặc ngành đào tạo..."
              className="flex-1"
            />
            <div className="flex flex-wrap items-center gap-2">
              {[
                { id: "all", label: "Tất cả" },
                { id: "reading", label: "Đang học" },
                { id: "completed", label: "Đã đọc" },
              ].map((t) => (
                <button
                  key={t.id}
                  type="button"
                  onClick={() => setGroup(t.id)}
                  className={`rounded-xl px-3 py-1.5 text-xs font-semibold transition ${
                    group === t.id
                      ? "bg-[var(--tlu-primary)] text-white"
                      : "bg-[var(--tlu-surface-muted)] text-[var(--tlu-text-muted)] hover:text-[var(--tlu-text)]"
                  }`}
                >
                  {t.label}
                </button>
              ))}
              <select
                value={domainFilter}
                onChange={(e) => setDomainFilter(e.target.value)}
                aria-label="Lọc theo lĩnh vực"
                className="rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] px-2.5 py-1.5 text-xs font-medium text-[var(--tlu-text)]"
              >
                <option value="">Tất cả ngành đào tạo</option>
                <option value="geotechnical_foundation">Kỹ thuật xây dựng / Nền móng</option>
                <option value="hydraulics">Thủy lợi</option>
                <option value="law">Pháp luật & An toàn xây dựng</option>
                <option value="economics">Kinh tế & Quản lý</option>
                <option value="it">Công nghệ thông tin</option>
                <option value="generic_textbook">Đa ngành khác</option>
              </select>
              <div className="inline-flex rounded-xl border border-[var(--tlu-border)] p-0.5 bg-[var(--tlu-surface-muted)]">
                <button
                  type="button"
                  onClick={() => setViewMode("shelf")}
                  aria-label="Hiển thị dạng kệ sách 3D"
                  className={`rounded-lg p-1.5 ${viewMode === "shelf" ? "bg-[var(--tlu-surface)] shadow-xs text-[var(--tlu-primary)]" : "text-slate-500"}`}
                >
                  <Grid className="h-4 w-4" />
                </button>
                <button
                  type="button"
                  onClick={() => setViewMode("list")}
                  aria-label="Hiển thị dạng danh sách"
                  className={`rounded-lg p-1.5 ${viewMode === "list" ? "bg-[var(--tlu-surface)] shadow-xs text-[var(--tlu-primary)]" : "text-slate-500"}`}
                >
                  <List className="h-4 w-4" />
                </button>
              </div>
            </div>
          </div>

          <div className="flex items-center justify-between">
            <h2 className="text-base sm:text-lg font-extrabold text-[var(--tlu-text)]">
              Thư viện Giáo trình Số ({books.length})
            </h2>
            {workspaceMode !== "student" && (
              <Link to="/studio" className="text-xs font-semibold text-[var(--tlu-primary)] hover:underline">
                + Nhập giáo trình trong Author Studio
              </Link>
            )}
          </div>

          {loading ? (
            <LoadingState label="Đang tải kệ giáo trình số..." />
          ) : books.length === 0 ? (
            <EmptyState
              title="Chưa tìm thấy giáo trình phù hợp"
              description="Thử thay đổi từ khóa tìm kiếm hoặc chọn bộ lọc ngành đào tạo khác."
            />
          ) : viewMode === "shelf" ? (
            <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
              {books.map((book) => (
                <BookCard key={book.id} book={book} viewMode="shelf" />
              ))}
            </div>
          ) : (
            <div className="space-y-4">
              {books.map((book) => (
                <BookCard key={book.id} book={book} viewMode="list" />
              ))}
            </div>
          )}
        </section>
      </main>

      <footer className="border-t border-[var(--tlu-border)] bg-[var(--tlu-surface)] py-5 text-center text-xs text-[var(--tlu-text-muted)]">
        <div className="mx-auto max-w-7xl px-4 flex flex-col sm:flex-row items-center justify-between gap-2">
          <div>
            <strong>{branding.platform_name}</strong> — {branding.institution}
          </div>
          <div>
            Phát triển: <strong>{branding.development_team}</strong> · GV hướng dẫn:{" "}
            <strong>{branding.advisors}</strong>
          </div>
        </div>
      </footer>
    </div>
  );
};
