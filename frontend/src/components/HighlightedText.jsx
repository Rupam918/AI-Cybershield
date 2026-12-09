const COLORS = {
  model: 'bg-cyan-400/15 text-cyan-200 decoration-cyan-400/70',
  suspicious_link: 'bg-red-400/20 text-red-200 decoration-red-400',
  otp_request: 'bg-red-400/20 text-red-200 decoration-red-400',
  credential_request: 'bg-red-400/20 text-red-200 decoration-red-400',
  financial_request: 'bg-red-400/20 text-red-200 decoration-red-400',
  threat: 'bg-red-400/20 text-red-200 decoration-red-400',
  urgency: 'bg-amber-400/20 text-amber-200 decoration-amber-400',
  reward_lure: 'bg-amber-400/20 text-amber-200 decoration-amber-400',
  attachment_lure: 'bg-amber-400/20 text-amber-200 decoration-amber-400',
  secrecy: 'bg-amber-400/20 text-amber-200 decoration-amber-400',
  impersonation: 'bg-orange-400/20 text-orange-200 decoration-orange-400',
};

/** Renders text with highlighted spans. Everything is plain text - links are never made clickable. */
export default function HighlightedText({ text, highlights = [], flags = [] }) {
  const label = Object.fromEntries(flags.map((f) => [f.category, f.label]));
  label.model = 'Phrase the AI model associates with scams';
  const hs = [...highlights].filter((h) => h.start >= 0 && h.end <= text.length).sort((a, b) => a.start - b.start);
  const parts = []; let pos = 0;
  hs.forEach((h, i) => {
    if (h.start < pos) return;
    if (h.start > pos) parts.push(<span key={`t${i}`}>{text.slice(pos, h.start)}</span>);
    parts.push(<mark key={`h${i}`} title={label[h.category] || h.category} className={`rounded px-0.5 underline decoration-2 underline-offset-2 ${COLORS[h.category] || COLORS.model}`}>{text.slice(h.start, h.end)}</mark>);
    pos = h.end;
  });
  if (pos < text.length) parts.push(<span key="end">{text.slice(pos)}</span>);
  const cats = [...new Set(hs.map((h) => h.category))];
  return (
    <div>
      <div className="max-h-72 overflow-auto whitespace-pre-wrap break-words rounded-xl border border-white/[0.07] bg-navy-900/80 p-4 font-mono text-[13px] leading-7 text-slate-300">{parts}</div>
      {cats.length > 0 && <div className="mt-2 flex flex-wrap gap-1.5">{cats.map((c) => <span key={c} className={`rounded-full px-2 py-0.5 text-[11px] ${COLORS[c] || COLORS.model}`}>{label[c] || c}</span>)}</div>}
    </div>
  );
}
