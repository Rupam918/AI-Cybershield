// Thin REST client for the FastAPI backend. All protected calls send the JWT as a Bearer token.
const BASE = import.meta.env.VITE_API_URL || "";

export const tokenStore = {
  get() { try { return localStorage.getItem("cs_token"); } catch { return null; } },
  set(t) { try { localStorage.setItem("cs_token", t); } catch { /* storage blocked */ } },
  clear() { try { localStorage.removeItem("cs_token"); } catch { /* ignore */ } },
};

export class ApiError extends Error {
  constructor(message, status) { super(message); this.status = status; }
}

async function request(path, { method = "GET", body, raw = false } = {}) {
  const headers = {};
  const token = tokenStore.get();
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers["Content-Type"] = "application/json";
  let res;
  try {
    res = await fetch(BASE + path, { method, headers, body: body !== undefined ? JSON.stringify(body) : undefined });
  } catch {
    throw new ApiError("Cannot reach the server. Is the backend running on port 8000?", 0);
  }
  if (res.status === 401 && token && !path.startsWith("/api/auth/login")) window.dispatchEvent(new Event("cs:unauthorized"));
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const j = await res.json();
      detail = Array.isArray(j.detail) ? j.detail.map((d) => d.msg.replace(/^Value error, /, "")).join("; ") : j.detail || detail;
    } catch { /* non-JSON error */ }
    throw new ApiError(detail, res.status);
  }
  if (raw) return res;
  if (res.status === 204) return null;
  return res.json();
}

const qs = (o) => {
  const p = new URLSearchParams();
  Object.entries(o || {}).forEach(([k, v]) => v !== undefined && v !== "" && v !== null && p.set(k, v));
  const s = p.toString();
  return s ? `?${s}` : "";
};

let samplesCache = null;

export const api = {
  health: () => request("/api/health"),
  login: (email, password) => request("/api/auth/login", { method: "POST", body: { email, password } }),
  register: (name, email, password) => request("/api/auth/register", { method: "POST", body: { name, email, password } }),
  demoLogin: () => request("/api/auth/demo", { method: "POST" }),
  me: () => request("/api/auth/me"),
  scan: (kind, value) => request(`/api/scan/${kind}`, { method: "POST", body: kind === "url" ? { url: value } : { text: value } }),
  scans: (params) => request(`/api/scans${qs(params)}`),
  scanById: (id) => request(`/api/scans/${id}`),
  deleteScan: (id) => request(`/api/scans/${id}`, { method: "DELETE" }),
  clearScans: () => request("/api/scans", { method: "DELETE" }),
  dashboard: () => request("/api/dashboard"),
  threatReport: (days = 30) => request(`/api/reports/summary?days=${days}`),
  feedback: (payload) => request("/api/feedback", { method: "POST", body: payload }),
  modelInfo: () => request("/api/model-info"),
  samples: async () => (samplesCache ||= await request("/api/samples")),
  adminOverview: () => request("/api/admin/overview"),
  async downloadPdf(id) {
    const res = await request(`/api/scans/${id}/report.pdf`, { raw: true });
    const url = URL.createObjectURL(await res.blob());
    const a = Object.assign(document.createElement("a"), { href: url, download: `cybershield-report-${id}.pdf` });
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
  },
};
