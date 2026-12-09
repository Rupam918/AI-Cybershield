import { useEffect, useState } from 'react';
import { verdictStyle } from '../lib/format';

const CX = 110, CY = 105, R = 84;
const pt = (v, r = R) => { const a = Math.PI * (1 - v / 100); return [CX + r * Math.cos(a), CY - r * Math.sin(a)]; };
const arc = (a, b) => { const [x1, y1] = pt(a), [x2, y2] = pt(b); return `M ${x1.toFixed(2)} ${y1.toFixed(2)} A ${R} ${R} 0 0 1 ${x2.toFixed(2)} ${y2.toFixed(2)}`; };

/** Animated semicircle gauge. Zones: Safe <35 · Suspicious 35-64 · High Risk 65+ (matches the backend thresholds). */
export default function RiskMeter({ score = 0, verdict = 'Safe', size = 280 }) {
  const [shown, setShown] = useState(0);
  const [num, setNum] = useState(0);
  useEffect(() => { setShown(0); const r = requestAnimationFrame(() => setShown(score)); return () => cancelAnimationFrame(r); }, [score]);
  useEffect(() => {
    let raf, t0;
    const step = (t) => { t0 ??= t; const p = Math.min((t - t0) / 900, 1); setNum(Math.round(score * (1 - Math.pow(1 - p, 3)))); if (p < 1) raf = requestAnimationFrame(step); };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [score]);
  const color = verdictStyle(verdict).hex;
  return (
    <div className="relative mx-auto" style={{ width: size, maxWidth: '100%' }} role="img" aria-label={`Risk score ${Math.round(score)} out of 100: ${verdict}`}>
      <svg viewBox="0 0 220 135" className="w-full overflow-visible">
        <defs><filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter></defs>
        <path d={arc(0, 100)} stroke="rgba(148,163,184,0.12)" strokeWidth="16" fill="none" strokeLinecap="round" />
        <path d={arc(0.5, 34.5)} stroke="#34d399" strokeWidth="16" fill="none" opacity=".85" strokeLinecap="round" />
        <path d={arc(35.5, 64.5)} stroke="#fbbf24" strokeWidth="16" fill="none" opacity=".85" strokeLinecap="round" />
        <path d={arc(65.5, 99.5)} stroke="#f87171" strokeWidth="16" fill="none" opacity=".85" strokeLinecap="round" />
        {[0, 35, 65, 100].map((t) => { const [x, y] = pt(t, R + 20); return <text key={t} x={x} y={y + 4} textAnchor="middle" fontSize="9" fill="#64748b">{t}</text>; })}
        <g style={{ transform: `rotate(${shown * 1.8}deg)`, transformOrigin: `${CX}px ${CY}px`, transition: 'transform 1.1s cubic-bezier(.2,.8,.2,1)' }} filter="url(#glow)">
          <line x1={CX} y1={CY} x2={CX - R + 14} y2={CY} stroke={color} strokeWidth="3.5" strokeLinecap="round" />
          <circle cx={CX - R + 10} cy={CY} r="4.5" fill={color} />
        </g>
        <circle cx={CX} cy={CY} r="9" fill="#0a1329" stroke={color} strokeWidth="3" />
      </svg>
      <div className="pointer-events-none absolute inset-x-0 bottom-0 text-center">
        <div className="font-display text-5xl font-semibold leading-none tabular-nums" style={{ color }}>{num}</div>
        <div className="mt-1 text-[11px] uppercase tracking-[0.2em] text-slate-500">risk score / 100</div>
      </div>
    </div>
  );
}
