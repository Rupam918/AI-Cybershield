export const fmtDate = (iso) => {
  if (!iso) return '';
  const d = new Date(iso);
  return isNaN(d) ? iso : d.toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' });
};
export const verdictStyle = (v) =>
  ({
    Safe: { text: 'text-emerald-300', bg: 'bg-emerald-400/10', border: 'border-emerald-400/30', hex: '#34d399' },
    Suspicious: { text: 'text-amber-300', bg: 'bg-amber-400/10', border: 'border-amber-400/30', hex: '#fbbf24' },
    'High Risk': { text: 'text-red-300', bg: 'bg-red-400/10', border: 'border-red-400/30', hex: '#f87171' },
  }[v] || { text: 'text-slate-300', bg: 'bg-white/5', border: 'border-white/10', hex: '#94a3b8' });
export const typeName = (t) => ({ url: 'URL', email: 'Email', sms: 'SMS' }[t] || t);
export const typeIcon = (t) => ({ url: 'link', email: 'mail', sms: 'message' }[t] || 'file');
