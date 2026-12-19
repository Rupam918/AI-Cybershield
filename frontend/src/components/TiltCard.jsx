import { useRef } from 'react';

/** Card that tilts toward the pointer (pure CSS 3D transform). */
export default function TiltCard({ children, className = '' }) {
  const ref = useRef(null);
  const move = (e) => {
    const el = ref.current; if (!el || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const r = el.getBoundingClientRect();
    const x = (e.clientX - r.left) / r.width - 0.5, y = (e.clientY - r.top) / r.height - 0.5;
    el.style.transform = `perspective(700px) rotateY(${x * 14}deg) rotateX(${-y * 14}deg) translateZ(8px)`;
  };
  const leave = () => { if (ref.current) ref.current.style.transform = ''; };
  return <div ref={ref} onPointerMove={move} onPointerLeave={leave} className={`transition-transform duration-200 ease-out will-change-transform ${className}`} style={{ transformStyle: 'preserve-3d' }}>{children}</div>;
}
