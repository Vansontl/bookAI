const TOKEN_KEY = "tlu_smartbook_token";

export function getAuthToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setAuthToken(token: string | null): void {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

export function withMediaToken(url?: string | null): string {
  if (!url) return "";
  const tok = getAuthToken();
  if (!tok || url.startsWith("http://") || url.startsWith("https://") || url.startsWith("data:") || url.startsWith("blob:") || url.includes("access_token=") || url.includes("ticket=")) {
    return url;
  }
  if (!url.startsWith("/storage/") && !url.startsWith("/api/v1/")) {
    return url;
  }
  return `${url}${url.includes("?") ? "&" : "?"}access_token=${encodeURIComponent(tok)}`;
}

export async function apiFetch<T = any>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getAuthToken();
  const headers = new Headers(init.headers || {});
  if (!(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }
  const resp = await fetch(`/api/v1${path}`, { ...init, headers });
  if (!resp.ok) {
    let detail = `Lỗi HTTP ${resp.status}`;
    try {
      const errJson = await resp.json();
      detail = errJson.detail || JSON.stringify(errJson);
    } catch {
      detail = await resp.text();
    }
    throw new Error(detail);
  }
  const ct = resp.headers.get("Content-Type") || "";
  if (ct.includes("application/json")) {
    return (await resp.json()) as T;
  }
  return (await resp.text()) as unknown as T;
}
