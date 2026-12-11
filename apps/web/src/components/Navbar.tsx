import React, { useEffect, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import {
  BookOpen,
  Boxes,
  Compass,
  Cpu,
  GraduationCap,
  Layers,
  Lock,
  LogIn,
  LogOut,
  Menu,
  Presentation,
  Search,
  Settings,
  Sparkles,
  Wrench,
  X,
  Zap,
} from "lucide-react";
import { useApp } from "../context/AppContext";

const NAV_ITEMS = [
  { to: "/", label: "Thư viện số", icon: Compass },
  { to: "/lab", label: "Phòng thí nghiệm & 3D", icon: Boxes },
  { to: "/equipment", label: "Máy móc 3D", icon: Wrench },
  { to: "/learning", label: "Ôn thi AI & Sơ đồ tư duy", icon: GraduationCap },
  { to: "/studio", label: "Author Studio", icon: Layers },
  { to: "/factory", label: "3D Factory", icon: Cpu },
  { to: "/teaching", label: "Giảng viên", icon: Presentation },
  { to: "/admin", label: "Quản trị", icon: Settings },
];

const QUICK_JUMP_ITEMS = [
  { label: "Mở sách 3D: Công nghệ xử lý nền móng", to: "/books/cong-nghe-xu-ly-nen-mong/read", tag: "Đọc sách 3D", auth: true },
  { label: "Trợ lý AI Hỏi đáp & Vấn đáp Ôn thi", to: "/learning?tab=ai_exam", tag: "Ôn thi AI", auth: true },
  { label: "Tạo & Chỉnh sửa Sơ đồ tư duy tương tác", to: "/learning?tab=mindmap", tag: "Mind Map", auth: true },
  { label: "44 Câu hỏi ôn tập gốc & Gợi ý 3 cấp độ", to: "/learning?tab=review", tag: "Câu hỏi gốc", auth: true },
  { label: "Thư viện Máy móc & Thiết bị 3D Trực quan (36 mô hình)", to: "/equipment", tag: "Thiết bị 3D", auth: false },
  { label: "Mô phỏng 3D: Cọc khoan nhồi 5 giai đoạn (Chương 4)", to: "/lab?sim=ch4-bored-pile-construction", tag: "3D WebGL", auth: false },
  { label: "Mô phỏng 3D: Bấc thấm PVD & Gia tải trước (Chương 2)", to: "/lab?sim=ch2-pvd-preloading-vacuum", tag: "3D WebGL", auth: false },
  { label: "Mô phỏng 3D: Màn chống thấm & Ống măng séc (Chương 3)", to: "/lab?sim=ch3-grout-curtain-sleeve-pipe", tag: "3D WebGL", auth: false },
  { label: "Mô phỏng 3D: Bảo vệ hố móng đô thị (Chương 5)", to: "/lab?sim=ch5-deep-excavation-urban", tag: "3D WebGL", auth: false },
  { label: "Bộ công cụ 11 Công thức tính địa kỹ thuật kiểm chứng", to: "/lab?calc=three_phase_soil", tag: "Tính toán", auth: false },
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
      <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur shadow-sm">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-2.5 gap-2">
          <Link to="/" className="flex items-center gap-2.5 min-w-0">
            <img
              src={branding.logo_url || "/tlu_logo.png"}
              alt={branding.institution}
              className="h-10 w-10 rounded-full border border-slate-200 bg-white object-contain p-0.5 shrink-0"
            />
            <div className="min-w-0">
              <div className="truncate text-sm font-extrabold tracking-tight" style={{ color: branding.primary_color }}>
                {branding.platform_name}
              </div>
              <div className="hidden sm:block truncate text-[11px] text-slate-500">{branding.slogan}</div>
            </div>
          </Link>

          <nav className="hidden xl:flex items-center gap-1">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              const active = location.pathname === item.to || (item.to !== "/" && location.pathname.startsWith(item.to));
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  className={`flex items-center gap-1.5 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition ${
                    active ? "bg-sky-50 text-sky-800 ring-1 ring-sky-200" : "text-slate-600 hover:bg-slate-100"
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  {item.label}
                </Link>
              );
            })}
          </nav>

          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => setQuickOpen(true)}
              title="Tìm nhanh học liệu & chức năng (Ctrl+K)"
              className="hidden sm:inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-[11px] font-semibold text-slate-600 hover:bg-slate-100"
            >
              <Search className="h-3.5 w-3.5 text-sky-700" />
              <span>Tìm nhanh</span>
              <kbd className="rounded bg-white px-1 py-0.5 text-[10px] font-mono text-slate-400 border border-slate-200">
                Ctrl+K
              </kbd>
            </button>

            <button
              type="button"
              onClick={() => setReduceMotion(!reduceMotion)}
              title="Giảm hiệu ứng chuyển động"
              className={`hidden md:inline-flex items-center gap-1 rounded-lg border px-2 py-1.5 text-[11px] font-medium ${
                reduceMotion ? "border-sky-300 bg-sky-50 text-sky-800" : "border-slate-200 text-slate-500 hover:bg-slate-50"
              }`}
            >
              <Sparkles className="h-3 w-3" />
              {reduceMotion ? "Đã giảm hiệu ứng" : "Chuyển động"}
            </button>

            {user ? (
              <div className="flex items-center gap-2">
                <div className="hidden sm:block text-right">
                  <div className="text-xs font-semibold text-slate-800">{user.full_name}</div>
                  <div className="text-[10px] uppercase tracking-wider text-sky-700 font-bold">{user.roles[0]}</div>
                </div>
                <button
                  type="button"
                  onClick={() => {
                    logout();
                    if (location.pathname.startsWith("/books/")) navigate("/");
                  }}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-100"
                >
                  <LogOut className="h-3.5 w-3.5" />
                  Thoát
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => openAuthModal()}
                className="inline-flex items-center gap-1.5 rounded-lg px-3.5 py-1.5 text-xs font-bold text-white shadow-sm hover:opacity-95"
                style={{ backgroundColor: branding.primary_color }}
              >
                <LogIn className="h-3.5 w-3.5" />
                Đăng nhập
              </button>
            )}

            <button
              type="button"
              onClick={() => setMobileMenu(!mobileMenu)}
              aria-label="Mở menu"
              className="xl:hidden rounded-lg border border-slate-200 p-1.5 text-slate-600"
            >
              {mobileMenu ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </button>
          </div>
        </div>

        {mobileMenu && (
          <div className="xl:hidden border-t border-slate-200 bg-white px-4 py-2.5 grid grid-cols-2 gap-1.5">
            {NAV_ITEMS.map((item) => {
              const Icon = item.icon;
              return (
                <Link
                  key={item.to}
                  to={item.to}
                  onClick={() => setMobileMenu(false)}
                  className="flex items-center gap-2 rounded-lg px-2.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-100"
                >
                  <Icon className="h-4 w-4 text-sky-700" />
                  {item.label}
                </Link>
              );
            })}
          </div>
        )}
      </header>

      {/* Quick Jump Command Palette (Ctrl+K) */}
      {quickOpen && (
        <div
          className="fixed inset-0 z-50 flex items-start justify-center bg-slate-900/50 pt-16 p-4 backdrop-blur-xs"
          onClick={() => setQuickOpen(false)}
        >
          <div
            className="w-full max-w-xl rounded-2xl bg-white shadow-2xl border border-slate-200 overflow-hidden"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-2 border-b border-slate-200 px-4 py-3">
              <Search className="h-4 w-4 text-sky-700" />
              <input
                autoFocus
                value={quickFilter}
                onChange={(e) => setQuickFilter(e.target.value)}
                placeholder="Gõ tên chương, mô hình 3D, công thức, sơ đồ tư duy, ôn thi AI..."
                className="flex-1 text-sm focus:outline-none"
              />
              <button type="button" onClick={() => setQuickOpen(false)} className="text-xs text-slate-400 hover:text-slate-700">
                ESC
              </button>
            </div>
            <div className="max-h-80 overflow-y-auto divide-y divide-slate-100 p-2">
              {filteredQuick.map((it) => (
                <button
                  key={it.to}
                  type="button"
                  onClick={() => {
                    setQuickOpen(false);
                    if (it.auth && !user) {
                      openAuthModal(it.to);
                    } else {
                      navigate(it.to);
                    }
                  }}
                  className="w-full flex items-center justify-between gap-2 rounded-xl px-3 py-2.5 text-left text-xs hover:bg-sky-50 transition"
                >
                  <span className="font-semibold text-slate-800 flex items-center gap-2">
                    {it.auth && !user && <Lock className="h-3.5 w-3.5 text-amber-600 shrink-0" />}
                    {it.label}
                  </span>
                  <span className="rounded-full bg-slate-100 px-2.5 py-0.5 text-[10px] font-bold text-sky-800 shrink-0">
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
          <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl border border-slate-200">
            <div className="flex items-center justify-between mb-3">
              <div className="flex items-center gap-2">
                <BookOpen className="h-5 w-5 text-sky-700" />
                <h2 className="text-lg font-extrabold text-slate-900">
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
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Họ và tên</label>
                    <input
                      required
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="Nguyễn Văn A"
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-sky-600 focus:outline-none"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">Mã sinh viên / Mã giảng viên (tùy chọn)</label>
                    <input
                      value={studentCode}
                      onChange={(e) => setStudentCode(e.target.value)}
                      placeholder="64CX12345"
                      className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-sky-600 focus:outline-none"
                    />
                  </div>
                </>
              )}
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Email trường (@tlu.edu.vn) / cá nhân</label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="student@tlu.edu.vn"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-sky-600 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Mật khẩu</label>
                <input
                  type="password"
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="••••••••"
                  className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-sky-600 focus:outline-none"
                />
              </div>
              <button
                type="submit"
                disabled={submitting}
                className="w-full rounded-xl py-2.5 text-sm font-bold text-white shadow hover:opacity-95 disabled:opacity-50"
                style={{ backgroundColor: branding.primary_color }}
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
                <div className="mt-4 border-t border-slate-200 pt-3">
                  <div className="flex items-center gap-1 text-[11px] font-bold text-slate-600 mb-2">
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
                        className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-left hover:bg-sky-50 hover:border-sky-300 transition"
                      >
                        <div className="font-bold text-slate-800">{label}</div>
                        <div className="text-[10px] text-slate-500 truncate">{em}</div>
                      </button>
                    ))}
                  </div>
                </div>
              );
            })()}

            <div className="mt-3 text-center text-xs text-slate-600">
              {mode === "login" ? (
                <button type="button" onClick={() => setMode("register")} className="text-sky-700 font-semibold hover:underline">
                  Chưa có tài khoản? Đăng ký sinh viên mới
                </button>
              ) : (
                <button type="button" onClick={() => setMode("login")} className="text-sky-700 font-semibold hover:underline">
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
