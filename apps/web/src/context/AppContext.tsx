import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { apiFetch, getAuthToken, setAuthToken } from "../lib/api";
import type { SystemBrandingConfig, UserInfo, WorkspaceMode } from "../types";

const DEFAULT_BRANDING: SystemBrandingConfig = {
  platform_name: "TLU SMARTBOOK STUDIO",
  platform_subtitle: "Intelligent Interactive Textbook and Virtual Learning Platform",
  slogan: "Đọc để hiểu – Quan sát để nhớ – Thực hành để vận dụng.",
  institution: "Trường Đại học Thủy lợi",
  development_team: "PentaMind",
  advisors: "TS. Nguyễn Văn Sơn, PGS.TS. Đồng Kim Hạnh",
  logo_url: "/tlu_logo.png",
  primary_color: "#0B4F8A",
  secondary_color: "#1E3A5F",
  accent_color: "#0EA5E9",
  ai_mode: "offline_curated",
};

interface AppContextValue {
  branding: SystemBrandingConfig;
  refreshBranding: () => Promise<void>;
  user: UserInfo | null;
  authLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName: string, code?: string) => Promise<void>;
  logout: () => void;
  authModalOpen: boolean;
  authRedirectPath: string | null;
  openAuthModal: (redirectTo?: string) => void;
  closeAuthModal: () => void;
  clearAuthRedirect: () => void;
  reduceMotion: boolean;
  setReduceMotion: (v: boolean) => void;
  theme: "light" | "dark";
  setTheme: (v: "light" | "dark") => void;
  workspaceMode: WorkspaceMode;
  setWorkspaceMode: (m: WorkspaceMode) => void;
  tutorEnabled: boolean;
  setTutorEnabled: (v: boolean) => void;
  toast: string | null;
  showToast: (msg: string) => void;
}

const AppContext = createContext<AppContextValue | undefined>(undefined);

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [branding, setBranding] = useState<SystemBrandingConfig>(DEFAULT_BRANDING);
  const [user, setUser] = useState<UserInfo | null>(null);
  const [authLoading, setAuthLoading] = useState<boolean>(() => Boolean(getAuthToken()));
  const [authModalOpen, setAuthModalOpen] = useState<boolean>(false);
  const [authRedirectPath, setAuthRedirectPath] = useState<string | null>(null);
  const [reduceMotion, setReduceMotion] = useState<boolean>(() => localStorage.getItem("tlu_reduce_motion") === "1");
  const [theme, setTheme] = useState<"light" | "dark">(() =>
    localStorage.getItem("tlu_theme") === "dark" ? "dark" : "light"
  );
  const [workspaceMode, setWorkspaceMode] = useState<WorkspaceMode>(() => {
    const saved = localStorage.getItem("tlu_workspace");
    return saved === "lecturer" || saved === "admin" ? saved : "student";
  });
  const [tutorEnabled, setTutorEnabled] = useState<boolean>(() => localStorage.getItem("tlu_tutor_enabled") !== "0");
  const [toast, setToast] = useState<string | null>(null);

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    setTimeout(() => setToast((cur) => (cur === msg ? null : cur)), 3800);
  }, []);

  const openAuthModal = useCallback((redirectTo?: string) => {
    if (redirectTo) setAuthRedirectPath(redirectTo);
    setAuthModalOpen(true);
  }, []);

  const closeAuthModal = useCallback(() => {
    setAuthModalOpen(false);
  }, []);

  const clearAuthRedirect = useCallback(() => {
    setAuthRedirectPath(null);
  }, []);

  const applyThemeVars = (cfg: SystemBrandingConfig) => {
    document.documentElement.style.setProperty("--brand-primary", cfg.primary_color || "#0B4F8A");
    document.documentElement.style.setProperty("--brand-secondary", cfg.secondary_color || "#1E3A5F");
    document.documentElement.style.setProperty("--brand-accent", cfg.accent_color || "#0EA5E9");
  };

  const refreshBranding = useCallback(async () => {
    try {
      const cfg = await apiFetch<SystemBrandingConfig>("/system/config");
      setBranding(cfg);
      applyThemeVars(cfg);
    } catch {
      applyThemeVars(DEFAULT_BRANDING);
    }
  }, []);

  useEffect(() => {
    refreshBranding();
    const tok = getAuthToken();
    if (tok) {
      setAuthLoading(true);
      apiFetch<UserInfo>("/auth/me")
        .then(setUser)
        .catch(() => {
          setAuthToken(null);
          setUser(null);
        })
        .finally(() => setAuthLoading(false));
    } else {
      setAuthLoading(false);
    }
  }, [refreshBranding]);

  useEffect(() => {
    localStorage.setItem("tlu_reduce_motion", reduceMotion ? "1" : "0");
    document.body.classList.toggle("reduce-motion", reduceMotion);
  }, [reduceMotion]);

  useEffect(() => {
    localStorage.setItem("tlu_theme", theme);
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  useEffect(() => {
    localStorage.setItem("tlu_workspace", workspaceMode);
  }, [workspaceMode]);

  useEffect(() => {
    localStorage.setItem("tlu_tutor_enabled", tutorEnabled ? "1" : "0");
  }, [tutorEnabled]);

  useEffect(() => {
    if (!user) {
      setWorkspaceMode("student");
      return;
    }
    const roles = user.roles || [];
    const canAdmin = roles.includes("system_admin") || roles.includes("unit_admin");
    const canLecturer = canAdmin || roles.some((r) => ["lecturer", "author", "editor", "reviewer", "producer"].includes(r));
    if (workspaceMode === "admin" && !canAdmin) setWorkspaceMode("student");
    else if (workspaceMode === "lecturer" && !canLecturer) setWorkspaceMode("student");
  }, [user, workspaceMode]);

  const login = async (email: string, password: string) => {
    const res = await apiFetch<{ access_token: string; user: UserInfo }>("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    setAuthToken(res.access_token);
    setUser(res.user);
    setAuthModalOpen(false);
    showToast(`Đã đăng nhập: ${res.user.full_name}`);
  };

  const register = async (email: string, password: string, fullName: string, code?: string) => {
    const res = await apiFetch<{ access_token: string; user: UserInfo }>("/auth/register", {
      method: "POST",
      body: JSON.stringify({ email, password, full_name: fullName, student_or_staff_code: code }),
    });
    setAuthToken(res.access_token);
    setUser(res.user);
    setAuthModalOpen(false);
    showToast(`Đăng ký thành công: ${res.user.full_name}`);
  };

  const logout = () => {
    setAuthToken(null);
    setUser(null);
    showToast("Đã đăng xuất.");
  };

  return (
    <AppContext.Provider
      value={{
        branding,
        refreshBranding,
        user,
        authLoading,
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
        toast,
        showToast,
      }}
    >
      {children}
      {toast && (
        <div
          role="status"
          className="fixed bottom-5 right-5 z-50 rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-medium text-white shadow-xl border border-slate-700"
        >
          {toast}
        </div>
      )}
    </AppContext.Provider>
  );
};

export function useApp(): AppContextValue {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used inside AppProvider");
  return ctx;
}
