import { useEffect } from 'react';
import { motion, useMotionValue, useSpring } from 'framer-motion';

/** Soft blue light that trails the pointer; also feeds each .card its local spotlight position. */
export default function CursorLight() {
  const x = useMotionValue(-600), y = useMotionValue(-600);
  const sx = useSpring(x, { stiffness: 120, damping: 22, mass: 0.6 }), sy = useSpring(y, { stiffness: 120, damping: 22, mass: 0.6 });
  useEffect(() => {
    if (!window.matchMedia('(hover: hover) and (pointer: fine)').matches) return undefined;
    const move = (e) => {
      x.set(e.clientX - 260); y.set(e.clientY - 260);
      const c = e.target.closest?.('.card');
      if (c) { const r = c.getBoundingClientRect(); c.style.setProperty('--mx', `${e.clientX - r.left}px`); c.style.setProperty('--my', `${e.clientY - r.top}px`); }
    };
    document.addEventListener('pointermove', move, { passive: true });
    return () => document.removeEventListener('pointermove', move);
  }, [x, y]);
  return <motion.div aria-hidden="true" className="pointer-events-none fixed left-0 top-0 z-0 hidden h-[520px] w-[520px] rounded-full md:block" style={{ x: sx, y: sy, background: 'radial-gradient(circle, rgba(77,134,255,.16), transparent 62%)' }} />;
}
