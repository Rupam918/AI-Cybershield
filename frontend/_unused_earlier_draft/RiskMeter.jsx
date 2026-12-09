import { useEffect, useState } from "react";
import { LEVELS } from "../lib/format";

const CX = 110, CY = 105, R = 84;
const pt = (score, r = R) => {
  const a = Math.PI * (1 - score / 100);           // 0 -> left, 100 -> right
  return [CX + r * Math.cos(a), CY - r * Math.sin(a)];
};
const arc = (from, to) => {
  const [x1, y1] = pt(from), [x2, y2] = pt(to);
  return `M ${x1.toFixed(2)} ${y1.toFixed(2)} A ${R} ${R} 0 0 1 ${x2.toFixed(2)} ${y2.toFixed(2)}`;
};

/** Animated semicircle risk gauge: green (<35) / amber (35-69) / red (70+). */
export default function RiskMeter({ score = 0, label = "Safe", size = 260 }) {
  const [shown, setShown] = useState(0);
  useEffect(() => {
    setShown(0);
    const raf = requestAnimationFrame(() => setShown(score));
    return () => cancelAnimationFrame(raf);
  }, [score]);

  // count-up for the number
  const [num, setNum] = useState(0);
  useEffect(() => {
    let raf, start;
    const step = (t) => {
      start ??= t;
      const p = Math.min((t - start) / 900, 1);
      setNum(Math.round(score * (1 - Math.pow(1 - p, 3))));
      if (p < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
    return () => cancelAnimationFrame(raf);
  }, [score]);

  const color = (LEVELS[label] || LEVELS.Safe).hex;
  return (
    <div className="relative mx-auto" style={{ width: size, maxWidth: "100%" }} role="img" aria-label={`Risk score ${score} out of 100, rated ${label}`}>
      <svg viewBox="0 0 220 135" className="w-full overflow-visible">
        <defs>
          <filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
        </defs>
        <path d={arc(0, 100)} stroke="rgba(148,163,184,0.12)" strokeWidth="16" fill="none" strokeLinecap="round" />
        <path d={arc(0.5, 34.5)} stroke="#34d399" strokeWidth="16" fill="none" opacity="0.85" strokeLinecap="round" />
        <path d={arc(35.5, 69.5)} stroke="#fbbf24" strokeWidth="16" fill="none" opacity="0.85" strokeLinecap="round" />
        <path d={arc(70.5, 99.5)} stroke="#fb7185" strokeWidth="16" fill="none" opacity="0.85" strokeLinecap="round" />
        {[0, 35, 70, 100].map((t) => { const [x, y] = pt(t, R + 20); return <text key={t} x={x} y={y + 4} textAnchor="middle" fontSize="9" fill="#64748b">{t}</text>; })}
        <g style={{ transform: `rotate(${shown * 1.8}deg)`, transformOrigin: `${CX}px ${CY}px`, transition: "transform 1.1s cubic-bezier(.2,.8,.2,1)" }} filter="url(#glow)">
          <line x1={CX} y1={CY} x2={CX - R + 14} y2={CY} stroke={color} strokeWidth="3.5" strokeLinecap="round" />
          <circle cx={CX - R + 10} cy={CY} r="4.5" fill={color} />
        </g>
        <circle cx={CX} cy={CY} r="9" fill="#0b1224" stroke={color} strokeWidth="3" />
      </svg>
      <div className="pointer-events-none absolute inset-x-0 bottom-0 text-center">
        <div className="font-display text-5xl font-semibold leading-none tabular-nums" style={{ color }}>{num}</div>
        <div className="mt-1 text-[11px] uppercase tracking-[0.2em] text-slate-500">risk score / 100</div>
      </div>
    </div>
  );
}
