import React, { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import {
  BookOpen,
  Boxes,
  Bot,
  Cpu,
  GraduationCap,
  Layers,
  Lock,
  LogIn,
  LogOut,
  Menu,
  Moon,
  NotebookPen,
  Presentation,
  Search,
  Settings,
  ShieldCheck,
  Sparkles,
  Sun,
  UserCheck,
  Wrench,
  X,
  Zap,
} from "lucide-react";
import { useApp } from "../context/AppContext";
import { Dropdown } from "./ui";

const STUDENT_NAV = [
  { to: "/", label: "Đọc giáo trình", shortLabel: "Đọc sách", icon: BookOpen, match: (p: string, s: string) => p === "/" || p.startsWith("/books") },
  { to: "/learning?tab=ai_exam", label: "Học cùng AI", shortLabel: "Học AI", icon: Bot, match: (p: string, s: string) => p === "/learning" && (s.includes("ai_exam") || !s) },
  { to: "/lab", label: "Khám phá 3D", shortLabel: "3D Lab", icon: Boxes, match: (p: string) => p === "/lab" || p === "/equipment" },
  { to: "/learning?tab=review", label: "Luyện tập", shortLabel: "Ôn tập", icon: GraduationCap, match: (p: string, s: string) => p === "/learning" && (s.includes("review") || s.includes("practice")) },
  { to: "/learning?tab=mindmap", label: "Sổ tay của tôi", shortLabel: "Sổ tay", icon: NotebookPen, match: (p: string, s: string) => p === "/learning" && (s.includes("mindmap") || s.includes("progress")) },
];

const LECTURER_NAV = [
  { to: "/", label: "Giáo trình", icon: BookOpen, match: (p: string) => p === "/" || p.startsWith("/books") },
  { to: "/studio", label: "Biên soạn học liệu", icon: Layers, match: (p: string) => p === "/studio" },
  { to: "/teaching", label: "Bài giảng thông minh", icon: Presentation, match: (p: string) => p === "/teaching" },
  { to: "/avatar-studio", label: "Nhân vật AI", icon: Sparkles, match: (p: string) => p === "/avatar-studio" },
  { to: "/factory", label: "Xưởng 3D", icon: Cpu, match: (p: string) => p === "/factory" },
];

const ADMIN_NAV = [
  { to: "/admin", label: "Tổng quan", icon: Settings, match: (p: string, s: string) => p === "/admin" && !s },
  { to: "/admin?tab=users", label: "Người dùng & Quyền", icon: UserCheck, match: (p: string, s: string) => p === "/admin" && s.includes("users") },
  { to: "/studio", label: "Giáo trình & Kiểm duyệt", icon: ShieldCheck, match: (p: string) => p === "/studio" },
  { to: "/factory", label: "Render Jobs", icon: Cpu, match: (p: string) => p === "/factory" },
  { to: "/avatar-studio", label: "Cấu hình Avatar AI", icon: Sparkles, match: (p: string) => p === "/avatar-studio" },
  { to: "/admin?tab=backup", label: "Hệ thống & Sao lưu", icon: Settings, match: (p: string, s: string) => p === "/admin" && s.includes("backup") },
];

const QUICK_JUMP_ITEMS = [
  { label: "Đọc sách 3D: Công nghệ xử lý nền móng", to: "/books/cong-nghe-xu-ly-nen-mong/read", tag: "Đọc giáo trình", auth: true },
  { label: "Lớp học Thông minh 3D (Bài giảng đồng bộ & Avatar)", to: "/classroom", tag: "Lớp học 3D", auth: false },
  { label: "Học cùng Trợ giảng AI Minh Anh (Hỏi đáp & Ôn thi)", to: "/learning?tab=ai_exam", tag: "Học cùng AI", auth: true },
  { label: "Sổ tay & Sơ đồ tư duy cá nhân", to: "/learning?tab=mindmap", tag: "Sổ tay", auth: true },
  { label: "44 Câu hỏi ôn tập gốc & Gợi ý 3 cấp độ", to: "/learning?tab=review", tag: "Luyện tập", auth: true },
  { label: "Khám phá 3D: Thi công Cọc khoan nhồi (Chương 4)", to: "/lab?sim=ch4-coc-khoan-nhoi", tag: "Khám phá 3D", auth: false },
  { label: "Thư viện Máy móc & Thiết bị 3D (36 mô hình)", to: "/equipment", tag: "Thiết bị 3D", auth: false },
  { label: "Mô phỏng 3D: Bấc thấm PVD & Gia tải trước (Chương 2)", to: "/lab?sim=ch2-bac-tham-gia-tai", tag: "Khám phá 3D", auth: false },
  { label: "Mô phỏng 3D: Màn chống thấm & Ống măng séc (Chương 3)", to: "/lab?sim=ch3-khoan-phut-man-chong-tham", tag: "Khám phá 3D", auth: false },
  { label: "Mô phỏng 3D: Bảo vệ hố móng đô thị (Chương 5)", to: "/lab?sim=ch5-ho-mong-he-chong-do", tag: "Khám phá 3D", auth: false },
  { label: "Bộ công cụ 11 Công thức tính địa kỹ thuật kiểm chứng", to: "/lab?tab=calc", tag: "Thí nghiệm & Tính toán", auth: false },
  { label: "Bài tập tình huống Hố móng tầng hầm Chương 5", to: "/lab?tab=case5", tag: "Tình huống", auth: true },
];

export const Navbar: React.FC = () => {
  const {
    branding,
    user,
    login,
    register,
    logout,
    authModalOpen,
    authRedirectPath,
    openAuthModal,
    closeAuthModal,
    clearAuthRedirect,
    reduceMotion,
    setReduceMotion,
    theme,
    setTheme,
    workspaceMode,
    setWorkspaceMode,
    tutorEnabled,
    setTutorEnabled,
  } = useApp();
  const location = useLocation();
  const navigate = useNavigate();

  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [studentCode, setStudentCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [mobileMenu, setMobileMenu] = useState(false);

  const [quickOpen, setQuickOpen] = useState(false);
  const [quickFilter, setQuickFilter] = useState("");

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setQuickOpen((v) => !v);
      } else if (e.key === "Escape") {
        setQuickOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const roles = user?.roles || [];
  const canAdmin = roles.includes("system_admin") || roles.includes("unit_admin");
  const canLecturer = canAdmin || roles.some((r) => ["lecturer", "author", "editor", "reviewer", "producer"].includes(r));

  const navItems =
    workspaceMode === "admin" && canAdmin
      ? ADMIN_NAV
      : workspaceMode === "lecturer" && canLecturer
      ? LECTURER_NAV
      : STUDENT_NAV;

  const finishAuthNavigation = () => {
    if (authRedirectPath) {
      const target = authRedirectPath;
      clearAuthRedirect();
      navigate(target);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (mode === "login") await login(email, password);
      else await register(email, password, fullName, studentCode || undefined);
      finishAuthNavigation();
    } catch (err: any) {
      setError(err.message || "Lỗi xác thực tài khoản");
    } finally {
      setSubmitting(false);
    }
  };

  const handleQuickDemoLogin = async (em: string, pw: string) => {
    setError(null);
    setEmail(em);
    setPassword(pw);
    setMode("login");
    setSubmitting(true);
    try {
      await login(em, pw);
      finishAuthNavigation();
    } catch (err: any) {
      setError(err.message || "Lỗi đăng nhập nhanh");
    } finally {
      setSubmitting(false);
    }
  };

  const filteredQuick = QUICK_JUMP_ITEMS.filter(
    (it) => !quickFilter.trim() || `${it.label} ${it.tag}`.toLowerCase().includes(quickFilter.toLowerCase())
  );

  return (
    <>
      <header className="sticky top-0 z-40 border-b border-[var(--tlu-border)] bg-[var(--tlu-surface)]/95 backdrop-blur">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-2.5 gap-3">
          <Link to="/" className="flex items-center gap-2.5 min-w-0">
            <img
              src={branding.logo_url || "/tlu_logo.png"}
              alt={branding.institution}
              className="h-9 w-9 rounded-full border border-[var(--tlu-border)] bg-white object-contain p-0.5 shrink-0"
            />
            <div className="min-w-0">
              <div className="truncate text-sm font-extrabold tracking-tight text-[var(--tlu-primary)]">
                {branding.platform_name}
              </div>
              <div className="hidden lg:block truncate text-[11px] text-[var(--tlu-text-muted)]">
                {workspaceMode === "lecturer"
                  ? "Không gian Giảng viên & Biên soạn"
                  : workspaceMode === "admin"
                  ? "Trung tâm Quản trị Hệ thống"
                  : branding.institution}
              </div>
            </div>
          </Link>

          {/* Primary Role-Scoped Navigation */}
          <nav className="hidden md:flex items-center gap-1" aria-label="Điều hướng chính">
            {navItems.map((item) => {
              const Icon = item.icon;
              const active = item.match(location.pathname, location.search);
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  className={`flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-semibold transition ${
                    active
                      ? "bg-sky-50 text-[var(--tlu-primary)] ring-1 ring-sky-200"
                      : "text-[var(--tlu-text-muted)] hover:bg-[var(--tlu-surface-muted)] hover:text-[var(--tlu-text)]"
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  <span>{item.label}</span>
                </Link>
              );
            })}
          </nav>

          {/* Compact Utility & Personal Dropdown */}
          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => setQuickOpen(true)}
              title="Tìm nhanh (Ctrl+K)"
              className="inline-flex items-center gap-1.5 rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface-muted)]/60 px-2.5 py-1.5 text-[11px] font-semibold text-[var(--tlu-text-muted)] hover:text-[var(--tlu-text)]"
            >
              <Search className="h-3.5 w-3.5 text-[var(--tlu-primary)]" />
              <span className="hidden sm:inline">Tìm nhanh</span>
            </button>

            {user ? (
              <Dropdown
                trigger={
                  <div className="flex items-center gap-2 rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] px-2.5 py-1 text-left hover:bg-[var(--tlu-surface-muted)]">
                    <div className="flex h-6 w-6 items-center justify-center rounded-full bg-[var(--tlu-primary)] text-[10px] font-bold text-white shrink-0">
                      {user.full_name.slice(0, 1).toUpperCase()}
                    </div>
                    <div className="hidden sm:block leading-tight">
                      <div className="text-[11px] font-bold text-[var(--tlu-text)] max-w-[130px] truncate">{user.full_name}</div>
                      <div className="text-[9px] font-bold uppercase text-[var(--tlu-primary)]">{workspaceMode}</div>
                    </div>
                  </div>
                }
              >
                <div className="p-2 space-y-1 text-xs">
                  <div className="px-2 py-1 text-[10px] font-bold uppercase tracking-wider text-[var(--tlu-text-muted)]">
                    Không gian làm việc
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      setWorkspaceMode("student");
                      navigate("/");
                    }}
                    className={`w-full flex items-center justify-between rounded-lg px-2.5 py-1.5 font-semibold ${
                      workspaceMode === "student" ? "bg-sky-50 text-[var(--tlu-primary)]" : "hover:bg-[var(--tlu-surface-muted)]"
                    }`}
                  >
                    <span>Không gian Sinh viên</span>
                    {workspaceMode === "student" && <span>✓</span>}
                  </button>
                  {canLecturer && (
                    <button
                      type="button"
                      onClick={() => {
                        setWorkspaceMode("lecturer");
                        navigate("/studio");
                      }}
                      className={`w-full flex items-center justify-between rounded-lg px-2.5 py-1.5 font-semibold ${
                        workspaceMode === "lecturer" ? "bg-sky-50 text-[var(--tlu-primary)]" : "hover:bg-[var(--tlu-surface-muted)]"
                      }`}
                    >
                      <span>Không gian Giảng viên</span>
                      {workspaceMode === "lecturer" && <span>✓</span>}
                    </button>
                  )}
                  {canAdmin && (
                    <button
                      type="button"
                      onClick={() => {
                        setWorkspaceMode("admin");
                        navigate("/admin");
                      }}
                      className={`w-full flex items-center justify-between rounded-lg px-2.5 py-1.5 font-semibold ${
                        workspaceMode === "admin" ? "bg-sky-50 text-[var(--tlu-primary)]" : "hover:bg-[var(--tlu-surface-muted)]"
                      }`}
                    >
                      <span>Quản trị viên</span>
                      {workspaceMode === "admin" && <span>✓</span>}
                    </button>
                  )}

                  <div className="my-1 border-t border-[var(--tlu-border)]" />
                  <Link
                    to="/equipment"
                    className="flex items-center gap-2 rounded-lg px-2.5 py-1.5 font-medium hover:bg-[var(--tlu-surface-muted)]"
                  >
                    <Wrench className="h-3.5 w-3.5 text-[var(--tlu-primary)]" />
                    Thư viện Máy móc 3D
                  </Link>
                  <button
                    type="button"
                    onClick={() => setTheme(theme === "light" ? "dark" : "light")}
                    className="w-full flex items-center justify-between rounded-lg px-2.5 py-1.5 font-medium hover:bg-[var(--tlu-surface-muted)]"
                  >
                    <span className="inline-flex items-center gap-2">
                      {theme === "light" ? <Moon className="h-3.5 w-3.5" /> : <Sun className="h-3.5 w-3.5" />}
                      Giao diện {theme === "light" ? "Tối" : "Sáng"}
                    </span>
                  </button>
                  <button
                    type="button"
                    onClick={() => setTutorEnabled(!tutorEnabled)}
                    className="w-full flex items-center justify-between rounded-lg px-2.5 py-1.5 font-medium hover:bg-[var(--tlu-surface-muted)]"
                  >
                    <span className="inline-flex items-center gap-2">
                      <Sparkles className="h-3.5 w-3.5 text-[var(--tlu-primary)]" />
                      Trợ giảng AI Trang chủ
                    </span>
                    <span>{tutorEnabled ? "Bật" : "Tắt"}</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => setReduceMotion(!reduceMotion)}
                    className="w-full flex items-center justify-between rounded-lg px-2.5 py-1.5 font-medium hover:bg-[var(--tlu-surface-muted)]"
                  >
                    <span>Giảm chuyển động</span>
                    <span>{reduceMotion ? "Bật" : "Tắt"}</span>
                  </button>
                  <div className="my-1 border-t border-[var(--tlu-border)]" />
                  <button
                    type="button"
                    onClick={() => {
                      logout();
                      if (location.pathname.startsWith("/books/")) navigate("/");
                    }}
                    className="w-full flex items-center gap-2 rounded-lg px-2.5 py-1.5 font-semibold text-red-700 hover:bg-red-50"
                  >
                    <LogOut className="h-3.5 w-3.5" />
                    Thoát
                  </button>
                </div>
              </Dropdown>
            ) : (
              <button
                type="button"
                onClick={() => openAuthModal()}
                className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-xl bg-[var(--tlu-primary)] px-3.5 py-1.5 text-xs font-bold text-white shadow-sm hover:opacity-95"
              >
                <LogIn className="h-3.5 w-3.5" />
                Đăng nhập
              </button>
            )}

            <button
              type="button"
              onClick={() => setMobileMenu(!mobileMenu)}
              aria-label="Mở menu"
              className="md:hidden rounded-lg border border-[var(--tlu-border)] p-1.5 text-[var(--tlu-text-muted)]"
            >
              {mobileMenu ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </button>
          </div>
        </div>

        {mobileMenu && (
          <div className="md:hidden border-t border-[var(--tlu-border)] bg-[var(--tlu-surface)] px-4 py-2.5 grid grid-cols-2 gap-1.5">
            {navItems.map((item) => {
              const Icon = item.icon;
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  onClick={() => setMobileMenu(false)}
                  className="flex items-center gap-2 rounded-lg px-2.5 py-2 text-xs font-semibold text-[var(--tlu-text)] hover:bg-[var(--tlu-surface-muted)]"
                >
                  <Icon className="h-4 w-4 text-[var(--tlu-primary)]" />
                  {item.label}
                </Link>
              );
            })}
          </div>
        )}
      </header>

      {/* Mobile Bottom Navigation Bar (thumb-friendly student learning dock) */}
      <nav
        aria-label="Điều hướng di động"
        className="md:hidden fixed bottom-0 inset-x-0 z-40 grid grid-cols-5 border-t border-[var(--tlu-border)] bg-[var(--tlu-surface)] shadow-[0_-4px_16px_rgba(15,23,42,0.08)]"
      >
        {STUDENT_NAV.map((item) => {
          const Icon = item.icon;
          const active = item.match(location.pathname, location.search);
          return (
            <Link
              key={item.to}
              to={item.to}
              className={`flex flex-col items-center justify-center py-2 text-[10px] font-semibold ${
                active ? "text-[var(--tlu-primary)]" : "text-[var(--tlu-text-muted)]"
              }`}
            >
              <Icon className="h-4 w-4 mb-0.5" />
              <span className="truncate max-w-[70px] whitespace-nowrap">{item.shortLabel}</span>
            </Link>
          );
        })}
      </nav>

      {/* Quick Jump Command Palette (Ctrl+K) */}
      {quickOpen && (
        <div
          className="fixed inset-0 z-50 flex items-start justify-center bg-slate-900/50 pt-16 p-4 backdrop-blur-xs"
          onClick={() => setQuickOpen(false)}
        >
          <div
            className="w-full max-w-xl rounded-2xl bg-[var(--tlu-surface)] shadow-2xl border border-[var(--tlu-border)] overflow-hidden"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-2 border-b border-[var(--tlu-border)] px-4 py-3">
              <Search className="h-4 w-4 text-[var(--tlu-primary)]" />
              <input
                autoFocus
                value={quickFilter}
                onChange={(e) => setQuickFilter(e.target.value)}
                placeholder="Gõ tên chương, mô hình 3D, công thức, sơ đồ tư duy, ôn thi AI..."
                className="flex-1 bg-transparent text-sm focus:outline-none"
              />
              <button type="button" onClick={() => setQuickOpen(false)} className="text-xs text-slate-400">
                ESC
              </button>
            </div>
            <div className="max-h-80 overflow-y-auto divide-y divide-[var(--tlu-border)] p-2">
              {filteredQuick.map((it) => (
                <button
                  key={it.to}
                  type="button"
                  onClick={() => {
                    setQuickOpen(false);
                    if (it.auth && !user) openAuthModal(it.to);
                    else navigate(it.to);
                  }}
                  className="w-full flex items-center justify-between gap-2 rounded-xl px-3 py-2.5 text-left text-xs hover:bg-sky-50 transition"
                >
                  <span className="font-semibold text-[var(--tlu-text)] flex items-center gap-2">
                    {it.auth && !user && <Lock className="h-3.5 w-3.5 text-amber-600 shrink-0" />}
                    {it.label}
                  </span>
                  <span className="rounded-full bg-[var(--tlu-surface-muted)] px-2.5 py-0.5 text-[10px] font-bold text-[var(--tlu-primary)] shrink-0">
                    {it.tag}
                  </span>
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Global Login / Registration Modal */}
      {authModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-xs">
          <div className="w-full max-w-md rounded-2xl bg-[var(--tlu-surface)] p-6 shadow-2xl border border-[var(--tlu-border)]">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <BookOpen className="h-5 w-5 text-[var(--tlu-primary)]" />
                <h2 className="text-lg font-extrabold text-[var(--tlu-text)]">
                  {mode === "login" ? "Đăng nhập TLU SmartBook" : "Đăng ký Tài khoản Sinh viên"}
                </h2>
              </div>
              <button
                type="button"
                onClick={() => {
                  closeAuthModal();
                  clearAuthRedirect();
                }}
                className="text-slate-400 hover:text-slate-600"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {authRedirectPath && (
              <div className="mb-3 flex items-center gap-2 rounded-xl bg-amber-50 border border-amber-200 px-3 py-2 text-xs text-amber-900">
                <Lock className="h-4 w-4 text-amber-600 shrink-0" />
                <span>Vui lòng đăng nhập tài khoản nhà trường để mở giáo trình điện tử và lưu dữ liệu học tập.</span>
              </div>
            )}

            {error && <div className="mb-3 rounded-lg bg-red-50 px-3 py-2 text-xs text-red-700 border border-red-200">{error}</div>}

            <form onSubmit={handleSubmit} className="space-y-3">
              {mode === "register" && (
                <>
                  <div>
                    <label className="block text-xs font-semibold mb-1">Họ và tên</label>
                    <input
                      required
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="Nguyễn Văn A"
                      className="w-full rounded-lg border border-[var(--tlu-border)] bg-transparent px-3 py-2 text-sm focus:border-[var(--tlu-primary)] focus:outline-none"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold mb-1">Mã sinh viên / Mã giảng viên (tùy chọn)</label>
                    <input
                      value={studentCode}
                      onChange={(e) => setStudentCode(e.target.value)}
                      placeholder="64CX12345"
                      className="w-full rounded-lg border border-[var(--tlu-border)] bg-transparent px-3 py-2 text-sm focus:border-[var(--tlu-primary)] focus:outline-none"
                    />
                  </div>
                </>
              )}
              <div>
                <label className="block text-xs font-semibold mb-1">Email trường (@tlu.edu.vn) / cá nhân</label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="student@tlu.edu.vn"
                  className="w-full rounded-lg border border-[var(--tlu-border)] bg-transparent px-3 py-2 text-sm focus:border-[var(--tlu-primary)] focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold mb-1">Mật khẩu</label>
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full rounded-lg border border-[var(--tlu-border)] bg-transparent px-3 py-2 text-sm focus:border-[var(--tlu-primary)] focus:outline-none"
                />
              </div>
              <button
                type="submit"
                disabled={submitting}
                className="w-full rounded-xl bg-[var(--tlu-primary)] py-2.5 text-sm font-bold text-white shadow hover:opacity-95 disabled:opacity-50"
              >
                {submitting ? "Đang xác thực..." : mode === "login" ? "Đăng nhập" : "Tạo tài khoản & Mở sách"}
              </button>
            </form>

            {(() => {
              const demoAccounts = (
                [
                  ["Sinh viên", "student@tlu.edu.vn", import.meta.env.VITE_DEMO_STUDENT_PASSWORD],
                  ["Giảng viên", "lecturer@tlu.edu.vn", import.meta.env.VITE_DEMO_LECTURER_PASSWORD],
                  ["Kiểm duyệt", "reviewer@tlu.edu.vn", import.meta.env.VITE_DEMO_REVIEWER_PASSWORD],
                  ["Quản trị viên", "admin@tlu.edu.vn", import.meta.env.VITE_DEMO_ADMIN_PASSWORD],
                ] as [string, string, string | undefined][]
              ).filter((item): item is [string, string, string] => Boolean(item[2]));
              if (demoAccounts.length === 0) return null;
              return (
                <div className="mt-4 border-t border-[var(--tlu-border)] pt-3">
                  <div className="flex items-center gap-1 text-[11px] font-bold text-[var(--tlu-text-muted)] mb-2">
                    <Zap className="h-3.5 w-3.5 text-amber-500" />
                    Đăng nhập nhanh 1 chạm (tài khoản kiểm thử cục bộ):
                  </div>
                  <div className="grid grid-cols-2 gap-1.5 text-[11px]">
                    {demoAccounts.map(([label, em, pw]) => (
                      <button
                        key={em}
                        type="button"
                        disabled={submitting}
                        onClick={() => handleQuickDemoLogin(em, pw)}
                        className="rounded-lg border border-[var(--tlu-border)] bg-[var(--tlu-surface-muted)]/50 px-2.5 py-1.5 text-left hover:border-sky-300 transition"
                      >
                        <div className="font-bold text-[var(--tlu-text)]">{label}</div>
                        <div className="text-[10px] text-[var(--tlu-text-muted)] truncate">{em}</div>
                      </button>
                    ))}
                  </div>
                </div>
              );
            })()}

            <div className="mt-3 text-center text-xs text-[var(--tlu-text-muted)]">
              {mode === "login" ? (
                <button type="button" onClick={() => setMode("register")} className="text-[var(--tlu-primary)] font-semibold hover:underline">
                  Chưa có tài khoản? Đăng ký sinh viên mới
                </button>
              ) : (
                <button type="button" onClick={() => setMode("login")} className="text-[var(--tlu-primary)] font-semibold hover:underline">
                  Đã có tài khoản? Quay lại đăng nhập
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
};
