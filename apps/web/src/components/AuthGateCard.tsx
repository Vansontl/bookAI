import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { ArrowLeft, Lock, LogIn, ShieldCheck, Zap } from "lucide-react";
import { useApp } from "../context/AppContext";

interface AuthGateCardProps {
  title?: string;
  description?: string;
}

export const AuthGateCard: React.FC<AuthGateCardProps> = ({
  title = "Yêu cầu Đăng nhập để Mở Giáo trình Số",
  description = "Theo quy định quản lý bản quyền học liệu của Trường Đại học Thủy lợi, người học và giảng viên cần đăng nhập tài khoản trước khi mở nội dung sách điện tử 3D, tạo sơ đồ tư duy cá nhân và sử dụng Trợ lý AI ôn thi.",
}) => {
  const { branding, openAuthModal, login } = useApp();
  const location = useLocation();
  const [busyEmail, setBusyEmail] = useState<string | null>(null);

  const currentUrl = location.pathname + location.search;

  const quickSignIn = async (email: string, pw: string) => {
    setBusyEmail(email);
    try {
      await login(email, pw);
    } finally {
      setBusyEmail(null);
    }
  };

  const demoAccounts = (
    [
      ["Sinh viên", "student@tlu.edu.vn", import.meta.env.VITE_DEMO_STUDENT_PASSWORD],
      ["Giảng viên", "lecturer@tlu.edu.vn", import.meta.env.VITE_DEMO_LECTURER_PASSWORD],
      ["Quản trị viên", "admin@tlu.edu.vn", import.meta.env.VITE_DEMO_ADMIN_PASSWORD],
    ] as [string, string, string | undefined][]
  ).filter((item): item is [string, string, string] => Boolean(item[2]));

  return (
    <div className="min-h-[calc(100vh-80px)] bg-slate-50 flex items-center justify-center p-4">
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-7 shadow-xl space-y-5">
        <div className="flex items-center gap-3">
          <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-amber-50 border border-amber-200 text-amber-700 shrink-0">
            <Lock className="h-6 w-6" />
          </div>
          <div>
            <div className="text-[11px] font-bold uppercase tracking-wider text-sky-700">{branding.institution}</div>
            <h1 className="text-lg font-extrabold text-slate-900">{title}</h1>
          </div>
        </div>

        <p className="text-xs sm:text-sm text-slate-600 leading-relaxed">{description}</p>

        <div className="rounded-xl bg-sky-50/70 border border-sky-200 p-3.5 text-xs text-slate-700 space-y-1.5">
          <div className="font-bold text-sky-900 flex items-center gap-1.5">
            <ShieldCheck className="h-4 w-4 text-sky-700" />
            Quyền lợi sau khi đăng nhập:
          </div>
          <ul className="list-disc pl-5 space-y-0.5 text-slate-600">
            <li>Đọc toàn văn sách 3D lật trang, phóng to vector 400% và tương tác Hotspot.</li>
            <li>Tự động tạo & chỉnh sửa Sơ đồ tư duy theo chương hoặc từ khóa, xuất ảnh PNG.</li>
            <li>Hỏi đáp & luyện vấn đáp ôn thi, làm đề thi thử bấm giờ cùng Trợ lý AI chuyên ngành.</li>
            <li>Đồng bộ tiến độ đọc, dấu trang, ghi chú cá nhân và bài làm tự luận.</li>
          </ul>
        </div>

        <div className="flex flex-wrap gap-2.5">
          <button
            type="button"
            onClick={() => openAuthModal(currentUrl)}
            className="flex-1 inline-flex items-center justify-center gap-2 rounded-xl px-5 py-2.5 text-sm font-bold text-white shadow hover:opacity-95"
            style={{ backgroundColor: branding.primary_color }}
          >
            <LogIn className="h-4 w-4" />
            Đăng nhập / Đăng ký tài khoản
          </button>
          <Link
            to="/"
            className="inline-flex items-center justify-center gap-1.5 rounded-xl border border-slate-200 px-4 py-2.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Về Thư viện
          </Link>
        </div>

        {demoAccounts.length > 0 && (
          <div className="border-t border-slate-200 pt-3.5">
            <div className="flex items-center gap-1.5 text-[11px] font-bold text-slate-500 mb-2">
              <Zap className="h-3.5 w-3.5 text-amber-500" />
              Đăng nhập trải nghiệm nhanh cục bộ (1 chạm):
            </div>
            <div className="grid grid-cols-3 gap-2 text-xs">
              {demoAccounts.map(([lbl, em, pw]) => (
                <button
                  key={em}
                  type="button"
                  disabled={Boolean(busyEmail)}
                  onClick={() => quickSignIn(em, pw)}
                  className="rounded-xl border border-slate-200 bg-slate-50 px-2.5 py-2 font-bold text-slate-800 hover:bg-sky-50 hover:border-sky-300 transition disabled:opacity-50"
                >
                  {busyEmail === em ? "Đang mở..." : lbl}
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
