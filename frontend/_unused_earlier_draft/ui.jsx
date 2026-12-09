import { useEffect } from "react";
import { AlertTriangle, Loader2, X } from "lucide-react";
import { LEVELS } from "../lib/format";

export function Logo({ size = 28 }) {
  return (
    <span className="inline-flex items-center gap-2.5">
      <img src="/shield.svg" width={size} height={size} alt="" />
      <span className="font-display text-lg font-semibold tracking-tight text-white">AI <span className="text-cyan-400">CyberShield</span></span>
    </span>
  );
}

export function LevelBadge({ label, className = "" }) {
  const l = LEVELS[label] || LEVELS.Safe;
  return (
    <span className={`inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-xs font-semibold ring-1 ${l.bg} ${l.text} ${l.ring} ${className}`}>
      <span className="h-1.5 w-1.5 rounded-full" style={{ background: l.hex }} />
      {label}
    </span>
  );
}

export function Spinner({ className = "" }) { return <Loader2 className={`animate-spin ${className}`} size={18} aria-label="Loading" />; }

export function PageHeader({ title, subtitle, icon: Icon, actions }) {
  return (
    <div className="reveal mb-6 flex flex-wrap items-start justify-between gap-4">
      <div className="flex items-start gap-3.5">
        {Icon && <span className="mt-0.5 grid h-11 w-11 shrink-0 place-items-center rounded-xl border border-cyan-400/20 bg-cyan-400/10 text-cyan-300"><Icon size={22} /></span>}
        <div>
          <h1 className="h-display text-2xl sm:text-[1.75rem]">{title}</h1>
          {subtitle && <p className="mt-1 max-w-2xl text-sm text-slate-400">{subtitle}</p>}
        </div>
      </div>
      {actions}
    </div>
  );
}

export function StatCard({ label, value, sub, icon: Icon, tone = "cyan", delay = "" }) {
  const tones = { cyan: "text-cyan-300 bg-cyan-400/10", safe: "text-emerald-300 bg-emerald-400/10", warn: "text-amber-300 bg-amber-400/10", danger: "text-rose-300 bg-rose-400/10" };
  return (
    <div className={`card-pad reveal ${delay}`}>
      <div className="flex items-center justify-between">
        <span className="text-xs font-medium uppercase tracking-wider text-slate-400">{label}</span>
        {Icon && <span className={`grid h-9 w-9 place-items-center rounded-lg ${tones[tone]}`}><Icon size={18} /></span>}
      </div>
      <div className="mt-3 font-display text-3xl font-semibold text-white tabular-nums">{value}</div>
      {sub && <div className="mt-1 text-xs text-slate-500">{sub}</div>}
    </div>
  );
}

export function ErrorNote({ children }) {
  if (!children) return null;
  return (
    <div role="alert" className="flex items-start gap-2.5 rounded-xl border border-rose-400/30 bg-rose-500/10 px-4 py-3 text-sm text-rose-200">
      <AlertTriangle size={18} className="mt-0.5 shrink-0" /> <span>{children}</span>
    </div>
  );
}

export function DemoBanner({ text }) {
  return (
    <div className="flex items-start gap-3 rounded-xl border border-amber-400/25 bg-amber-400/[0.07] px-4 py-3 text-sm text-amber-100/90">
      <span className="mt-0.5 rounded bg-amber-400/20 px-1.5 py-0.5 text-[10px] font-bold uppercase tracking-wider text-amber-300">Demo mode</span>
      <span>{text || "Predictions come from a model trained on a synthetic demonstration dataset. They are indicative only and not production-grade."}</span>
    </div>
  );
}

export function Modal({ open, onClose, title, children, wide }) {
  useEffect(() => {
    if (!open) return;
    const onKey = (e) => e.key === "Escape" && onClose();
    document.addEventListener("keydown", onKey);
    document.body.style.overflow = "hidden";
    return () => { document.removeEventListener("keydown", onKey); document.body.style.overflow = ""; };
  }, [open, onClose]);
  if (!open) return null;
  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-black/70 p-3 backdrop-blur-sm sm:p-8" onMouseDown={(e) => e.target === e.currentTarget && onClose()}>
      <div role="dialog" aria-modal="true" aria-label={title} className={`reveal relative w-full ${wide ? "max-w-4xl" : "max-w-md"} rounded-2xl border border-white/10 bg-ink-900 p-5 shadow-2xl sm:p-6`}>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="h-display text-lg">{title}</h2>
          <button onClick={onClose} className="rounded-lg p-1.5 text-slate-400 hover:bg-white/10 hover:text-white" aria-label="Close"><X size={18} /></button>
        </div>
        {children}
      </div>
    </div>
  );
}

export function Empty({ icon: Icon, title, text, action }) {
  return (
    <div className="flex flex-col items-center px-6 py-14 text-center">
      {Icon && <span className="mb-4 grid h-14 w-14 place-items-center rounded-2xl border border-white/10 bg-white/[0.03] text-slate-500"><Icon size={26} /></span>}
      <h3 className="font-display text-lg text-white">{title}</h3>
      {text && <p className="mt-1 max-w-sm text-sm text-slate-400">{text}</p>}
      {action && <div className="mt-5">{action}</div>}
    </div>
  );
}

export function PageLoader() {
  return <div className="grid min-h-[40vh] place-items-center text-cyan-300"><Spinner className="!h-7 !w-7" /></div>;
}
