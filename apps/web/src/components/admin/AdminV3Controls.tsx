import React, { useEffect, useState } from "react";
import { Database, RefreshCw, RotateCcw, Shield } from "lucide-react";
import { apiFetch } from "../../lib/api";
import { useApp } from "../../context/AppContext";

const ROLE_OPTIONS = [
  { value: "student", label: "Sinh viên (student)" },
  { value: "lecturer", label: "Giảng viên (lecturer)" },
  { value: "editor", label: "Biên tập viên (editor)" },
  { value: "reviewer", label: "Thẩm định viên (reviewer)" },
  { value: "producer", label: "Sản xuất 3D (producer)" },
  { value: "system_admin", label: "Quản trị viên (system_admin)" },
  { value: "guest", label: "Khách (guest)" },
];

export const AdminUserRoleControl: React.FC<{
  targetUser: { id: string; full_name: string; roles: string[] };
  onUpdated?: () => void;
}> = ({ targetUser, onUpdated }) => {
  const { showToast } = useApp();
  const [role, setRole] = useState<string>(targetUser.roles?.[0] || "student");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    setRole(targetUser.roles?.[0] || "student");
  }, [targetUser.roles]);

  const handleAssign = async (nextRole: string) => {
    setRole(nextRole);
    setSaving(true);
    try {
      await apiFetch(`/admin/users/${targetUser.id}/roles`, {
        method: "POST",
        body: JSON.stringify({ roles: [nextRole] }),
      });
      showToast(`Đã cập nhật quyền cho ${targetUser.full_name}: ${nextRole}`);
      onUpdated?.();
    } catch (err: any) {
      showToast(err.message || "Không thể phân quyền tài khoản");
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="flex items-center gap-1.5">
      <Shield className="h-3.5 w-3.5 text-sky-700 shrink-0" />
      <select
        value={role}
        disabled={saving}
        onChange={(e) => handleAssign(e.target.value)}
        aria-label={`Phân quyền cho ${targetUser.full_name}`}
        className="rounded-lg border border-slate-200 bg-white px-2 py-1 text-[11px] font-bold text-slate-800"
      >
        {ROLE_OPTIONS.map((opt) => (
          <option key={opt.value} value={opt.value}>
            {opt.label}
          </option>
        ))}
      </select>
    </div>
  );
};

interface BackupEntry {
  filename: string;
  size_bytes: number;
  modified_at: string;
}

export const AdminBackupPanel: React.FC = () => {
  const { showToast } = useApp();
  const [backups, setBackups] = useState<BackupEntry[]>([]);
  const [busy, setBusy] = useState(false);

  const loadBackups = async () => {
    try {
      const res = await apiFetch<{ items: BackupEntry[] }>("/admin/backups");
      setBackups(res.items || []);
    } catch {
      setBackups([]);
    }
  };

  useEffect(() => {
    loadBackups();
  }, []);

  const createBackup = async () => {
    setBusy(true);
    try {
      const res = await apiFetch<{ filename: string }>("/admin/backup", { method: "POST" });
      showToast(`Đã tạo bản sao lưu CSDL: ${res.filename}`);
      await loadBackups();
    } catch (err: any) {
      showToast(err.message || "Sao lưu CSDL thất bại");
    } finally {
      setBusy(false);
    }
  };

  const restoreBackup = async (filename: string) => {
    if (!window.confirm(`Xác nhận khôi phục CSDL từ bản "${filename}"? Hệ thống sẽ tự tạo bản dự phòng trước khi ghi đè.`)) {
      return;
    }
    setBusy(true);
    try {
      await apiFetch("/admin/restore", {
        method: "POST",
        body: JSON.stringify({ filename }),
      });
      showToast(`Đã khôi phục CSDL từ ${filename}. Nên tải lại trang để đồng bộ dữ liệu.`);
      await loadBackups();
    } catch (err: any) {
      showToast(err.message || "Khôi phục CSDL thất bại");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm space-y-3 text-xs">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2 className="text-sm font-extrabold text-slate-900 flex items-center gap-2">
          <Database className="h-4 w-4 text-sky-700" />
          Sao lưu & Khôi phục Cơ sở dữ liệu ({backups.length})
        </h2>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={loadBackups}
            disabled={busy}
            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 font-semibold text-slate-700 hover:bg-slate-50"
          >
            <RefreshCw className="h-3.5 w-3.5" /> Làm mới
          </button>
          <button
            type="button"
            onClick={createBackup}
            disabled={busy}
            className="inline-flex items-center gap-1 rounded-lg bg-[#0B4F8A] px-3 py-1.5 font-bold text-white hover:bg-sky-800 disabled:opacity-50"
          >
            <Database className="h-3.5 w-3.5" /> Tạo bản sao lưu ngay
          </button>
        </div>
      </div>

      {backups.length === 0 ? (
        <p className="text-slate-500">Chưa có bản sao lưu SQLite thủ công nào trong thư mục backups.</p>
      ) : (
        <div className="space-y-1.5 max-h-56 overflow-y-auto">
          {backups.map((b) => (
            <div
              key={b.filename}
              className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2"
            >
              <div>
                <div className="font-mono font-bold text-slate-900">{b.filename}</div>
                <div className="text-[11px] text-slate-500">
                  {(b.size_bytes / 1024 / 1024).toFixed(2)} MB • {b.modified_at}
                </div>
              </div>
              <button
                type="button"
                disabled={busy}
                onClick={() => restoreBackup(b.filename)}
                className="inline-flex items-center gap-1 rounded-lg border border-amber-300 bg-amber-50 px-2.5 py-1 font-bold text-amber-900 hover:bg-amber-100"
              >
                <RotateCcw className="h-3 w-3" /> Khôi phục
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
