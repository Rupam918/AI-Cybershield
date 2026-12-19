import { motion, useMotionValue, useSpring, useTransform } from 'framer-motion';

/** Spring-driven 3D tilt toward the pointer; children can sit on a raised layer with translateZ. */
export default function TiltCard({ children, className = '', max = 10 }) {
  const mx = useMotionValue(0), my = useMotionValue(0);
  const rx = useSpring(useTransform(my, [-0.5, 0.5], [max, -max]), { stiffness: 220, damping: 18 });
  const ry = useSpring(useTransform(mx, [-0.5, 0.5], [-max, max]), { stiffness: 220, damping: 18 });
  const move = (e) => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const r = e.currentTarget.getBoundingClientRect();
    mx.set((e.clientX - r.left) / r.width - 0.5); my.set((e.clientY - r.top) / r.height - 0.5);
  };
  const leave = () => { mx.set(0); my.set(0); };
  return (
    <motion.div onPointerMove={move} onPointerLeave={leave} className={className} style={{ rotateX: rx, rotateY: ry, transformPerspective: 900, transformStyle: 'preserve-3d' }} whileHover={{ scale: 1.02 }}>
      {children}
    </motion.div>
  );
}
