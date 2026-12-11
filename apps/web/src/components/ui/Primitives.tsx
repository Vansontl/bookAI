import React, { useState, useRef, useEffect } from "react";
import { AlertCircle, ChevronDown, Inbox, Loader2, Search, X } from "lucide-react";

export interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "outline" | "ghost" | "danger";
  size?: "sm" | "md" | "lg";
}

export const Button: React.FC<ButtonProps> = ({
  variant = "primary",
  size = "md",
  className = "",
  children,
  ...rest
}) => {
  const base =
    "inline-flex items-center justify-center gap-1.5 rounded-xl font-semibold transition focus:outline-none focus:ring-2 focus:ring-sky-500/40 disabled:opacity-50 disabled:cursor-not-allowed";
  const variants: Record<string, string> = {
    primary: "bg-[var(--tlu-primary)] text-white hover:opacity-95 shadow-sm",
    secondary: "bg-[var(--tlu-secondary)] text-white hover:opacity-95",
    outline: "border border-[var(--tlu-border)] bg-[var(--tlu-surface)] text-[var(--tlu-text)] hover:bg-[var(--tlu-surface-muted)]",
    ghost: "text-[var(--tlu-text-muted)] hover:bg-[var(--tlu-surface-muted)] hover:text-[var(--tlu-text)]",
    danger: "bg-[var(--tlu-red)] text-white hover:opacity-95",
  };
  const sizes: Record<string, string> = {
    sm: "px-3 py-1.5 text-xs",
    md: "px-4 py-2 text-xs sm:text-sm",
    lg: "px-5 py-2.5 text-sm",
  };
  return (
    <button type={rest.type || "button"} className={`${base} ${variants[variant]} ${sizes[size]} ${className}`} {...rest}>
      {children}
    </button>
  );
};

export interface IconButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  label: string;
  active?: boolean;
}

export const IconButton: React.FC<IconButtonProps> = ({ label, active, className = "", children, ...rest }) => (
  <button
    type={rest.type || "button"}
    title={label}
    aria-label={label}
    className={`inline-flex items-center justify-center rounded-lg p-2 text-xs font-medium transition ${
      active
        ? "bg-sky-50 text-[var(--tlu-primary)] ring-1 ring-sky-200"
        : "text-[var(--tlu-text-muted)] hover:bg-[var(--tlu-surface-muted)]"
    } ${className}`}
    {...rest}
  >
    {children}
  </button>
);

export const Card: React.FC<{ className?: string; children: React.ReactNode }> = ({ className = "", children }) => (
  <div className={`rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] shadow-sm ${className}`}>
    {children}
  </div>
);

export const Progress: React.FC<{ value: number; max?: number; label?: string; className?: string }> = ({
  value,
  max = 100,
  label,
  className = "",
}) => {
  const pct = Math.max(0, Math.min(100, (value / Math.max(1, max)) * 100));
  return (
    <div className={`space-y-1 ${className}`}>
      {label && (
        <div className="flex items-center justify-between text-[11px] font-medium text-[var(--tlu-text-muted)]">
          <span>{label}</span>
          <span className="font-bold text-[var(--tlu-primary)]">{Math.round(pct)}%</span>
        </div>
      )}
      <div className="h-2 w-full overflow-hidden rounded-full bg-[var(--tlu-surface-muted)]">
        <div
          className="h-full rounded-full bg-[var(--tlu-primary)] transition-all duration-300"
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
};

export const Tooltip: React.FC<{ text: string; children: React.ReactNode }> = ({ text, children }) => (
  <span className="inline-flex" title={text}>
    {children}
  </span>
);

export const EmptyState: React.FC<{ title: string; description?: string; action?: React.ReactNode }> = ({
  title,
  description,
  action,
}) => (
  <Card className="p-8 text-center space-y-2.5 border-dashed">
    <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-full bg-[var(--tlu-surface-muted)] text-[var(--tlu-text-muted)]">
      <Inbox className="h-5 w-5" />
    </div>
    <h3 className="text-sm font-bold text-[var(--tlu-text)]">{title}</h3>
    {description && <p className="text-xs text-[var(--tlu-text-muted)] max-w-md mx-auto">{description}</p>}
    {action && <div className="pt-1">{action}</div>}
  </Card>
);

export const LoadingState: React.FC<{ label?: string }> = ({ label = "Đang tải dữ liệu học tập..." }) => (
  <div className="flex items-center justify-center gap-2 p-8 text-xs font-medium text-[var(--tlu-text-muted)]">
    <Loader2 className="h-4 w-4 animate-spin text-[var(--tlu-primary)]" />
    <span>{label}</span>
  </div>
);

export const ErrorState: React.FC<{ message: string; onRetry?: () => void }> = ({ message, onRetry }) => (
  <Card className="p-5 border-red-200 bg-red-50/70 text-red-900 space-y-2">
    <div className="flex items-center gap-2 text-xs font-bold">
      <AlertCircle className="h-4 w-4 text-red-600 shrink-0" />
      <span>{message}</span>
    </div>
    {onRetry && (
      <Button size="sm" variant="outline" onClick={onRetry}>
        Thử lại
      </Button>
    )}
  </Card>
);

export const SearchBox: React.FC<{
  value: string;
  onChange: (v: string) => void;
  placeholder?: string;
  className?: string;
}> = ({ value, onChange, placeholder = "Tìm kiếm...", className = "" }) => (
  <div className={`relative ${className}`}>
    <Search className="pointer-events-none absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-400" />
    <input
      type="text"
      value={value}
      onChange={(e) => onChange(e.target.value)}
      placeholder={placeholder}
      className="w-full rounded-xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] pl-9 pr-8 py-2 text-xs sm:text-sm text-[var(--tlu-text)] focus:border-[var(--tlu-primary)] focus:outline-none"
    />
    {value && (
      <button
        type="button"
        onClick={() => onChange("")}
        aria-label="Xóa tìm kiếm"
        className="absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
      >
        <X className="h-3.5 w-3.5" />
      </button>
    )}
  </div>
);

export interface TabOption {
  id: string;
  label: string;
  icon?: React.ReactNode;
  badge?: string | number;
}

export const Tabs: React.FC<{
  items: TabOption[];
  value: string;
  onChange: (id: string) => void;
  className?: string;
}> = ({ items, value, onChange, className = "" }) => (
  <div className={`flex flex-wrap gap-1.5 ${className}`} role="tablist">
    {items.map((item) => {
      const active = item.id === value;
      return (
        <button
          key={item.id}
          type="button"
          role="tab"
          aria-selected={active}
          onClick={() => onChange(item.id)}
          className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-semibold transition ${
            active
              ? "bg-[var(--tlu-primary)] text-white shadow-sm"
              : "bg-[var(--tlu-surface)] border border-[var(--tlu-border)] text-[var(--tlu-text-muted)] hover:bg-[var(--tlu-surface-muted)]"
          }`}
        >
          {item.icon}
          <span>{item.label}</span>
          {item.badge !== undefined && (
            <span
              className={`rounded-full px-1.5 py-0.5 text-[10px] font-bold ${
                active ? "bg-white/20 text-white" : "bg-slate-100 text-slate-700"
              }`}
            >
              {item.badge}
            </span>
          )}
        </button>
      );
    })}
  </div>
);

export const Dropdown: React.FC<{
  trigger: React.ReactNode;
  children: React.ReactNode;
  align?: "left" | "right";
}> = ({ trigger, children, align = "right" }) => {
  const [open, setOpen] = useState(false);
  const wrapRef = useRef<HTMLDivElement | null>(null);
  useEffect(() => {
    const onDoc = (e: MouseEvent) => {
      if (wrapRef.current && !wrapRef.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", onDoc);
    return () => document.removeEventListener("mousedown", onDoc);
  }, []);
  return (
    <div ref={wrapRef} className="relative inline-block">
      <button type="button" onClick={() => setOpen((v) => !v)} className="inline-flex items-center gap-1">
        {trigger}
        <ChevronDown className="h-3.5 w-3.5 opacity-70" />
      </button>
      {open && (
        <div
          onClick={() => setOpen(false)}
          className={`absolute ${align === "right" ? "right-0" : "left-0"} mt-2 z-50 min-w-[230px] rounded-2xl border border-[var(--tlu-border)] bg-[var(--tlu-surface)] p-1.5 shadow-xl`}
        >
          {children}
        </div>
      )}
    </div>
  );
};
