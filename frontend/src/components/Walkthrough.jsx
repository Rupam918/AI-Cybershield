import { useCallback, useEffect, useRef, useState } from 'react';
import Icon from './Icon';

/** Swipeable slide walkthrough: arrows, dots, keyboard, swipe, pauses on hover/focus. */
export default function Walkthrough({ slides, interval = 7000 }) {
  const [i, setI] = useState(0);
  const [paused, setPaused] = useState(false);
  const start = useRef(null);
  const n = slides.length;
  const go = useCallback((k) => setI(((k % n) + n) % n), [n]);

  useEffect(() => {
    if (paused || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return undefined;
    const t = setTimeout(() => go(i + 1), interval);
    return () => clearTimeout(t);
  }, [i, paused, go, interval]);

  const onKey = (e) => { if (e.key === 'ArrowRight') go(i + 1); if (e.key === 'ArrowLeft') go(i - 1); };
  const down = (e) => { start.current = e.clientX; };
  const up = (e) => { if (start.current == null) return; const d = e.clientX - start.current; if (Math.abs(d) > 50) go(i + (d < 0 ? 1 : -1)); start.current = null; };

  return (
    <div role="region" aria-roledescription="carousel" aria-label="How a check works" tabIndex={0} onKeyDown={onKey}
      onMouseEnter={() => setPaused(true)} onMouseLeave={() => setPaused(false)} onFocus={() => setPaused(true)} onBlur={() => setPaused(false)}>
      <div className="overflow-hidden rounded-2xl border border-ink/[0.1] bg-navy-850/60 shadow-[0_30px_80px_-40px_rgba(47,102,245,.7),inset_0_1px_0_rgba(255,255,255,.06)] backdrop-blur-xl" onPointerDown={down} onPointerUp={up} style={{ touchAction: 'pan-y' }}>
        <div className="flex transition-transform duration-500 ease-[cubic-bezier(.3,.8,.2,1)]" style={{ transform: `translateX(-${i * 100}%)` }}>
          {slides.map((s, k) => (
            <div key={s.title} className="grid w-full shrink-0 items-center gap-8 p-6 sm:p-10 md:grid-cols-2" role="group" aria-roledescription="slide" aria-label={`${k + 1} of ${n}`} aria-hidden={k !== i}>
              <div>
                <div className="text-sm font-semibold text-cyan-300">Step {k + 1} of {n}</div>
                <h3 className="h-display mt-2 text-3xl sm:text-4xl">{s.title}</h3>
                <p className="mt-3 max-w-md leading-relaxed text-slate-400">{s.text}</p>
              </div>
              <div className="min-w-0">{s.visual}</div>
            </div>
          ))}
        </div>
      </div>
      <div className="mt-4 flex items-center justify-between">
        <div className="flex gap-2" role="tablist" aria-label="Choose a step">
          {slides.map((s, k) => <button key={s.title} role="tab" aria-selected={k === i} aria-label={`Step ${k + 1}: ${s.title}`} onClick={() => go(k)} className={`h-2 rounded-full transition-all ${k === i ? 'w-8 bg-cyan-300 shadow-[0_0_12px_rgba(77,134,255,.9)]' : 'w-2 bg-ink/25 hover:bg-ink/50'}`} />)}
        </div>
        <div className="flex gap-2">
          <button className="btn-ghost !p-2.5" onClick={() => go(i - 1)} aria-label="Previous step"><Icon name="chevronLeft" className="h-4 w-4" /></button>
          <button className="btn-ghost !p-2.5" onClick={() => go(i + 1)} aria-label="Next step"><Icon name="chevronRight" className="h-4 w-4" /></button>
        </div>
      </div>
    </div>
  );
}
