const BASE = (
  import.meta.env.VITE_API_URL ||
  'https://ai-cybershield-5.onrender.com'
).replace(/\/+$/, '');

export class ApiError extends Error {
  constructor(message, status) { super(message); this.status = status; }
}

export const tokenStore = {
  get() { try { return localStorage.getItem('cs_token'); } catch { return null; } },
  set(t) { try { localStorage.setItem('cs_token', t); } catch { /* storage blocked: session only */ } },
  clear() { try { localStorage.removeItem('cs_token'); } catch { /* ignore */ } },
};

async function request(path, { method = 'GET', body, raw = false } = {}) {
  const headers = {};
  const token = tokenStore.get();
  if (token) headers.Authorization = `Bearer ${token}`;
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  let res;
  try {
    res = await fetch(BASE + path, { method, headers, body: body !== undefined ? JSON.stringify(body) : undefined });
  } catch {
    throw new ApiError('Cannot reach the server. Is the backend running on port 8000?', 0);
  }
  if (res.status === 401 && token) window.dispatchEvent(new Event('cs-unauthorized'));
  if (!res.ok) {
    let msg = `Request failed (${res.status})`;
    try { const j = await res.json(); msg = typeof j.detail === 'string' ? j.detail : JSON.stringify(j.detail); } catch { /* not json */ }
    throw new ApiError(msg, res.status);
  }
  return raw ? res : res.json();
}

const qs = (o) => { const p = new URLSearchParams(); Object.entries(o).forEach(([k, v]) => v !== '' && v != null && p.set(k, v)); const s = p.toString(); return s ? `?${s}` : ''; };

export const api = {
  register: (b) => request('/api/auth/register', { method: 'POST', body: b }),
  login: (b) => request('/api/auth/login', { method: 'POST', body: b }),
  demo: () => request('/api/auth/demo', { method: 'POST' }),
  me: () => request('/api/auth/me'),
  scan: (kind, value) => request(`/api/scan/${kind}`, { method: 'POST', body: kind === 'url' ? { url: value } : { text: value } }),
  scans: (filters = {}) => request(`/api/scans${qs(filters)}`),
  getScan: (id) => request(`/api/scans/${id}`),
  deleteScan: (id) => request(`/api/scans/${id}`, { method: 'DELETE' }),
  clearScans: () => request('/api/scans', { method: 'DELETE' }),
  dashboard: () => request('/api/dashboard/stats'),
  threats: () => request('/api/reports/threats'),
  awareness: () => request('/api/awareness'),
  samples: () => request('/api/samples'),
  modelInfo: () => request('/api/model/info'),
  feedback: (b) => request('/api/feedback', { method: 'POST', body: b }),
  adminOverview: () => request('/api/admin/overview'),
  adminUsers: () => request('/api/admin/users'),
  adminFeedback: () => request('/api/admin/feedback'),
  adminRetrain: () => request('/api/admin/retrain', { method: 'POST' }),
  async downloadPdf(id) {
    const res = await request(`/api/scans/${id}/pdf`, { raw: true });
    const url = URL.createObjectURL(await res.blob());
    const a = document.createElement('a');
    a.href = url; a.download = `cybershield-report-${id}.pdf`; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
  },
};
