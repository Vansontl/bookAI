import React from "react";
import { X } from "lucide-react";

export const Dialog: React.FC<{
  open: boolean;
  onClose: () => void;
  title?: string;
  maxWidthClass?: string;
  children: React.ReactNode;
}> = ({ open, onClose, title, maxWidthClass = "max-w-lg", children }) => {
  if (!open) return null;
  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/55 p-4 backdrop-blur-xs"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        className={`w-full ${maxWidthClass} rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-5 shadow-2xl`}
        onClick={(e) => e.stopPropagation()}
      >
        {title && (
          <div className="mb-3 flex items-center justify-between border-b border-[var(--tlu-border)] pb-2.5">
            <h3 className="text-sm font-extrabold text-[var(--tlu-text)]">{title}</h3>
            <button
              type="button"
              onClick={onClose}
              aria-label="Đóng hộp thoại"
              className="rounded-lg p-1 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        )}
        {children}
      </div>
    </div>
  );
};

export const Drawer: React.FC<{
  open: boolean;
  onClose: () => void;
  side?: "left" | "right";
  title?: string;
  children: React.ReactNode;
}> = ({ open, onClose, side = "right", title, children }) => {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex bg-slate-900/45" onClick={onClose}>
      <aside
        onClick={(e) => e.stopPropagation()}
        className={`h-full w-80 max-w-[88vw] bg-[var(--tlu-surface)] border-[var(--tlu-border)] shadow-2xl flex flex-col ${
          side === "right" ? "ml-auto border-l" : "mr-auto border-r"
        }`}
      >
        <div className="flex items-center justify-between border-b border-[var(--tlu-border)] px-4 py-3">
          <span className="text-xs font-extrabold text-[var(--tlu-text)]">{title}</span>
          <button type="button" onClick={onClose} className="rounded-lg p-1 text-slate-400 hover:bg-slate-100">
            <X className="h-4 w-4" />
          </button>
        </div>
        <div className="flex-1 overflow-y-auto p-3">{children}</div>
      </aside>
    </div>
  );
};

export const BottomSheet: React.FC<{
  open: boolean;
  onClose: () => void;
  title?: string;
  children: React.ReactNode;
}> = ({ open, onClose, title, children }) => {
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-slate-900/45 lg:hidden" onClick={onClose}>
      <div
        onClick={(e) => e.stopPropagation()}
        className="w-full max-h-[82vh] rounded-t-2xl border-t border-[var(--tlu-border)] bg-[var(--tlu-surface)] shadow-2xl flex flex-col"
      >
        <div className="flex items-center justify-between border-b border-[var(--tlu-border)] px-4 py-3">
          <span className="text-xs font-extrabold text-[var(--tlu-text)]">{title || "Chi tiết"}</span>
          <button type="button" onClick={onClose} aria-label="Đóng bảng" className="rounded-lg p-1 text-slate-400">
            <X className="h-4 w-4" />
          </button>
        </div>
        <div className="flex-1 overflow-y-auto p-4">{children}</div>
      </div>
    </div>
  );
};
