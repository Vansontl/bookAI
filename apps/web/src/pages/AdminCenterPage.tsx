import React, { useEffect, useState } from "react";
import { Download, Palette, Save, Shield, Users } from "lucide-react";
import { apiFetch, getAuthToken } from "../lib/api";
import { useApp } from "../context/AppContext";
import { AuthGateCard } from "../components/AuthGateCard";
import { AdminBackupPanel, AdminUserRoleControl } from "../components/admin/AdminV3Controls";

export const AdminCenterPage: React.FC = () => {
  const { user, branding, refreshBranding, showToast } = useApp();
  const [dashboard, setDashboard] = useState<any>(null);
  const [users, setUsers] = useState<any[]>([]);
  const [books, setBooks] = useState<any[]>([]);
  const [auditLogs, setAuditLogs] = useState<any[]>([]);

  const [cfgForm, setCfgForm] = useState({ ...branding, ai_api_key: "" });

  useEffect(() => {
    setCfgForm({ ...branding, ai_api_key: "" });
  }, [branding]);

  const loadAdminData = async () => {
    if (!user) return;
    try {
      const [dRes, uRes, bRes, aRes] = await Promise.all([
        apiFetch("/admin/dashboard").catch(() => null),
        apiFetch<{ items: any[] }>("/admin/users").catch(() => ({ items: [] })),
        apiFetch<{ items: any[] }>("/books").catch(() => ({ items: [] })),
        apiFetch<{ items: any[] }>("/admin/audit-logs?limit=25").catch(() => ({ items: [] })),
      ]);
      setDashboard(dRes);
      setUsers(uRes.items);
      setBooks(bRes.items);
      setAuditLogs(aRes.items);
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadAdminData();
  }, [user]);

  const saveConfig = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const payload: Record<string, any> = { ...cfgForm };
      if (!payload.ai_api_key) delete payload.ai_api_key;
      await apiFetch("/system/config", { method: "PUT", body: JSON.stringify(payload) });
      await refreshBranding();
      showToast("Đã cập nhật cấu hình Thương hiệu & AI toàn hệ thống!");
    } catch (err: any) {
      showToast(err.message);
    }
  };

  const downloadExcelWorkbook = async () => {
    const token = getAuthToken();
    const resp = await fetch("/api/v1/admin/export-review-workbook.xlsx", {
      headers: token ? { Authorization: `Bearer ${token}` } : {},
    });
    if (!resp.ok) {
      showToast("Tải tệp Excel thất bại (yêu cầu tài khoản Quản trị/Giảng viên).");
      return;
    }
    const blob = await resp.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "TLU_SmartBook_Expert_Review.xlsx";
    a.click();
    URL.revokeObjectURL(url);
  };

  if (!user) {
    return (
      <AuthGateCard
        title="Đăng nhập Trung tâm Quản trị (Admin Center)"
        description="Vui lòng đăng nhập bằng tài khoản Quản trị viên (admin@tlu.edu.vn) để cấu hình thương hiệu, quản lý người dùng, phân quyền RBAC và xuất Excel rà soát chuyên gia."
      />
    );
  }

  return (
    <div className="min-h-screen bg-slate-50 py-6 px-4">
      <div className="mx-auto max-w-7xl space-y-6">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm flex flex-wrap items-center justify-between gap-4">
          <div>
            <h1 className="text-xl font-extrabold text-slate-900">SmartBook Admin Center — Quản trị Hệ thống</h1>
            <p className="text-xs text-slate-500 mt-0.5">
              Cấu hình động thương hiệu, logo, màu sắc, chế độ AI, phân quyền RBAC, phạm vi truy cập giáo trình và xuất Excel rà soát chuyên gia.
            </p>
          </div>
          <button
            type="button"
            onClick={downloadExcelWorkbook}
            className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-bold text-white hover:bg-emerald-700"
          >
            <Download className="h-4 w-4" /> Xuất Excel Chuyên gia Rà soát (.xlsx)
          </button>
        </div>

        {/* Live Metrics */}
        {dashboard && (
          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 text-xs">
            {[
              ["Sách đã xuất bản", `${dashboard.published_books} / ${dashboard.total_books}`],
              ["Chờ kiểm duyệt", dashboard.pending_review_count],
              ["Render Job lỗi", dashboard.failed_render_jobs],
              ["Tổng tài khoản", dashboard.total_users],
              ["Dung lượng lưu trữ", `${dashboard.storage_used_mb} MB`],
            ].map(([lbl, val]) => (
              <div key={String(lbl)} className="rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
                <div className="text-slate-500">{lbl}</div>
                <div className="text-xl font-extrabold text-slate-900 mt-1">{val}</div>
              </div>
            ))}
          </div>
        )}

        {/* Branding & AI Runtime Config */}
        <form onSubmit={saveConfig} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-4 text-xs">
          <div className="flex items-center gap-2 text-sm font-extrabold text-slate-900">
            <Palette className="h-4 w-4 text-sky-700" /> Cấu hình Thương hiệu, Đội ngũ & AI Runtime (Không mã hóa cứng)
          </div>
          <div className="grid sm:grid-cols-3 gap-3">
            <div>
              <label className="font-bold text-slate-700">Tên nền tảng:</label>
              <input
                type="text"
                value={cfgForm.platform_name}
                onChange={(e) => setCfgForm({ ...cfgForm, platform_name: e.target.value })}
                className="mt-1 w-full rounded-lg border px-2.5 py-1.5"
              />
            </div>
            <div>
              <label className="font-bold text-slate-700">Khẩu hiệu:</label>
              <input
                type="text"
                value={cfgForm.slogan}
                onChange={(e) => setCfgForm({ ...cfgForm, slogan: e.target.value })}
                className="mt-1 w-full rounded-lg border px-2.5 py-1.5"
              />
            </div>
            <div>
              <label className="font-bold text-slate-700">Cơ sở đào tạo:</label>
              <input
                type="text"
                value={cfgForm.institution}
                onChange={(e) => setCfgForm({ ...cfgForm, institution: e.target.value })}
                className="mt-1 w-full rounded-lg border px-2.5 py-1.5"
              />
            </div>
            <div>
              <label className="font-bold text-slate-700">Nhóm phát triển:</label>
              <input
                type="text"
                value={cfgForm.development_team}
                onChange={(e) => setCfgForm({ ...cfgForm, development_team: e.target.value })}
                className="mt-1 w-full rounded-lg border px-2.5 py-1.5"
              />
            </div>
            <div>
              <label className="font-bold text-slate-700">Giảng viên hướng dẫn:</label>
              <input
                type="text"
                value={cfgForm.advisors}
                onChange={(e) => setCfgForm({ ...cfgForm, advisors: e.target.value })}
                className="mt-1 w-full rounded-lg border px-2.5 py-1.5"
              />
            </div>
            <div>
              <label className="font-bold text-slate-700">Đường dẫn Logo & Màu chủ đạo:</label>
              <div className="mt-1 flex gap-2">
                <input
                  type="text"
                  value={cfgForm.logo_url}
                  onChange={(e) => setCfgForm({ ...cfgForm, logo_url: e.target.value })}
                  className="flex-1 rounded-lg border px-2.5 py-1.5"
                />
                <input
                  type="color"
                  value={cfgForm.primary_color}
                  onChange={(e) => setCfgForm({ ...cfgForm, primary_color: e.target.value })}
                  className="h-8 w-10 rounded border"
                />
              </div>
            </div>
            <div>
              <label className="font-bold text-slate-700">Chế độ AI học tập:</label>
              <select
                value={cfgForm.ai_mode}
                onChange={(e) => setCfgForm({ ...cfgForm, ai_mode: e.target.value })}
                className="mt-1 w-full rounded-lg border px-2.5 py-1.5 font-semibold"
              >
                <option value="offline_curated">offline_curated (Zero Paid API)</option>
                <option value="ollama">ollama (Local LLM hợp lệ)</option>
                <option value="openai_compatible">openai_compatible (API chính thức)</option>
                <option value="gemini_official">gemini_official (API chính thức)</option>
              </select>
            </div>
            <div>
              <label className="font-bold text-slate-700">AI Endpoint Base URL / Model:</label>
              <input
                type="text"
                value={cfgForm.ai_base_url || ""}
                onChange={(e) => setCfgForm({ ...cfgForm, ai_base_url: e.target.value })}
                placeholder="http://localhost:11434/v1"
                className="mt-1 w-full rounded-lg border px-2.5 py-1.5"
              />
            </div>
            <div>
              <label className="font-bold text-slate-700">API Key (Lưu phía server nếu dùng API):</label>
              <input
                type="password"
                value={cfgForm.ai_api_key}
                onChange={(e) => setCfgForm({ ...cfgForm, ai_api_key: e.target.value })}
                placeholder="Để trống để giữ nguyên..."
                className="mt-1 w-full rounded-lg border px-2.5 py-1.5"
              />
            </div>
          </div>
          <button
            type="submit"
            className="inline-flex items-center gap-1.5 rounded-xl bg-[#0B4F8A] px-4 py-2 font-bold text-white hover:bg-sky-800"
          >
            <Save className="h-4 w-4" /> Lưu cấu hình hệ thống
          </button>
        </form>

        {/* Books Access & RBAC Users */}
        <div className="grid gap-6 lg:grid-cols-2 text-xs">
          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
            <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
              <Shield className="h-4 w-4 text-sky-700" /> Quyền truy cập & Xuất bản Giáo trình
            </h2>
            {books.map((b) => (
              <div key={b.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 p-3">
                <div>
                  <div className="font-bold text-slate-900">{b.title}</div>
                  <div className="text-slate-500">Slug: {b.slug} • Trạng thái: {b.status}</div>
                </div>
                <select
                  value={b.access_scope}
                  onChange={async (e) => {
                    await apiFetch(`/admin/books/${b.id}/access`, {
                      method: "PATCH",
                      body: JSON.stringify({ access_scope: e.target.value }),
                    });
                    loadAdminData();
                    showToast("Đã cập nhật phạm vi truy cập giáo trình.");
                  }}
                  className="rounded-lg border px-2.5 py-1 font-semibold"
                >
                  <option value="public">Công khai (public)</option>
                  <option value="authenticated">Cần đăng nhập (authenticated)</option>
                  <option value="course">Theo lớp học phần (course)</option>
                  <option value="restricted">Giới hạn đơn vị/lớp (restricted)</option>
                </select>
              </div>
            ))}
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3">
            <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
              <Users className="h-4 w-4 text-sky-700" /> Tài khoản & Phân quyền RBAC ({users.length})
            </h2>
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {users.map((u) => (
                <div key={u.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 p-2.5">
                  <div>
                    <div className="font-bold">{u.full_name}</div>
                    <div className="text-slate-500">{u.email}</div>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="rounded bg-sky-50 border border-sky-200 px-2 py-0.5 font-bold text-sky-800">
                      {u.roles.join(", ")}
                    </span>
                    <AdminUserRoleControl targetUser={u} onUpdated={loadAdminData} />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <AdminBackupPanel />

        {/* Audit Logs */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3 text-xs">
          <h2 className="text-sm font-extrabold text-slate-900">Nhật ký Kiểm soát Hệ thống (Audit Logs)</h2>
          <div className="max-h-56 overflow-y-auto space-y-1">
            {auditLogs.map((l) => (
              <div key={l.id} className="flex flex-wrap justify-between rounded bg-slate-50 px-3 py-1.5 font-mono text-[11px]">
                <span>{l.action} • {l.entity_type}:{l.entity_id}</span>
                <span className="text-slate-400">{l.created_at}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
