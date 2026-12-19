import { useEffect } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import Icon from './Icon';
import { verdictStyle } from '../lib/format';

export function VerdictBadge({ verdict, className = '' }) {
  const s = verdictStyle(verdict);
  return <span className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold ${s.text} ${s.bg} ${s.border} ${className}`}><span className="h-1.5 w-1.5 rounded-full" style={{ background: s.hex }} />{verdict}</span>;
}

export function Spinner({ label = 'Loading…' }) {
  return <div className="flex items-center justify-center gap-3 py-16 text-sm text-slate-400" role="status"><span className="h-5 w-5 animate-spin rounded-full border-2 border-cyan-400 border-t-transparent" />{label}</div>;
}

export function ErrorNote({ children }) {
  if (!children) return null;
  return <div role="alert" className="flex items-start gap-2 rounded-xl border border-red-400/30 bg-red-500/10 px-3.5 py-3 text-sm text-red-200"><Icon name="alert" className="mt-0.5 h-4 w-4 shrink-0" />{children}</div>;
}

export function PageHeader({ title, subtitle, children }) {
  return (
    <div className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between fade-up">
      <div><h1 className="h-display text-2xl sm:text-3xl">{title}</h1>{subtitle && <p className="mt-1 max-w-2xl text-sm text-slate-400">{subtitle}</p>}</div>
      {children && <div className="flex flex-wrap gap-2">{children}</div>}
    </div>
  );
}

export function StatCard({ label, value, hint, icon, tone = 'cyan' }) {
  const tones = { cyan: 'text-cyan-300 bg-cyan-400/10', green: 'text-emerald-300 bg-emerald-400/10', amber: 'text-amber-300 bg-amber-400/10', red: 'text-red-300 bg-red-400/10', blue: 'text-blue-300 bg-blue-400/10' };
  return (
    <div className="card card-pad fade-up transition duration-300 hover:-translate-y-1">
      <div className="flex items-start justify-between">
        <div className="text-sm font-semibold text-slate-400">{label}</div>
        <span className={`rounded-xl p-2.5 shadow-[0_0_24px_-6px_currentColor] ${tones[tone]}`}><Icon name={icon} className="h-4 w-4" /></span>
      </div>
      <div className="mt-3 font-display text-3xl font-semibold tabular-nums text-ink">{value}</div>
      {hint && <div className="mt-1 text-xs text-slate-500">{hint}</div>}
    </div>
  );
}

export function EmptyState({ title, text, children }) {
  return <div className="card card-pad text-center"><div className="mx-auto mb-3 grid h-12 w-12 place-items-center rounded-2xl bg-cyan-400/10 text-cyan-300"><Icon name="shield" className="h-6 w-6" /></div><h3 className="font-display text-lg text-ink">{title}</h3><p className="mx-auto mt-1 max-w-md text-sm text-slate-400">{text}</p><div className="mt-4 flex flex-wrap justify-center gap-2">{children}</div></div>;
}

export function Modal({ open, onClose, title, children, wide }) {
  useEffect(() => {
    if (!open) return undefined;
    const onKey = (e) => e.key === 'Escape' && onClose();
    document.addEventListener('keydown', onKey);
    document.body.style.overflow = 'hidden';
    return () => { document.removeEventListener('keydown', onKey); document.body.style.overflow = ''; };
  }, [open, onClose]);
  return (
    <AnimatePresence>
      {open && (
        <motion.div className="fixed inset-0 z-50 flex items-start justify-center overflow-y-auto bg-navy-950/80 p-3 backdrop-blur-md sm:p-8" onMouseDown={(e) => e.target === e.currentTarget && onClose()} role="dialog" aria-modal="true" aria-label={title}
          initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
          <motion.div className={`card brackets relative my-auto w-full ${wide ? 'max-w-4xl' : 'max-w-md'} !bg-navy-900/90 p-5 sm:p-6`} initial={{ opacity: 0, y: 24, scale: 0.97 }} animate={{ opacity: 1, y: 0, scale: 1 }} exit={{ opacity: 0, y: 12, scale: 0.98 }} transition={{ type: 'spring', stiffness: 380, damping: 30 }}>
            <div className="mb-4 flex items-center justify-between"><h2 className="font-display text-lg text-ink">{title}</h2><button className="btn-ghost !p-2" onClick={onClose} aria-label="Close"><Icon name="x" className="h-4 w-4" /></button></div>
            {children}
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
