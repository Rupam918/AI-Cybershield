import { useEffect, useMemo, useRef } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import * as THREE from 'three';

const LINK = 2.35;

/** Drifting particles joined by glowing links whenever two are close. The pointer acts as an extra node. */
function Network({ count, pointer }) {
  const group = useRef();
  const lines = useRef();
  const maxLines = count * 5;
  const { pos, vel } = useMemo(() => {
    const pos = new Float32Array(count * 3), vel = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      pos[i * 3] = (Math.random() - 0.5) * 20; pos[i * 3 + 1] = (Math.random() - 0.5) * 11; pos[i * 3 + 2] = (Math.random() - 0.5) * 5;
      vel[i * 3] = (Math.random() - 0.5) * 0.35; vel[i * 3 + 1] = (Math.random() - 0.5) * 0.35; vel[i * 3 + 2] = (Math.random() - 0.5) * 0.12;
    }
    return { pos, vel };
  }, [count]);
  const linePos = useMemo(() => new Float32Array(maxLines * 6), [maxLines]);
  const pts = useRef();

  useFrame((state, dt) => {
    const d = Math.min(dt, 0.05);
    for (let i = 0; i < count; i++) {
      for (let k = 0; k < 3; k++) {
        const j = i * 3 + k, lim = k === 0 ? 10 : k === 1 ? 5.5 : 2.5;
        pos[j] += vel[j] * d;
        if (pos[j] > lim || pos[j] < -lim) vel[j] *= -1;
      }
    }
    const v = state.viewport;
    const px = pointer.current.x * v.width * 0.5 * 1.05, py = pointer.current.y * v.height * 0.5 * 1.05;
    let n = 0;
    const seg = (ax, ay, az, bx, by, bz) => {
      if (n >= maxLines) return;
      const o = n * 6; linePos[o] = ax; linePos[o + 1] = ay; linePos[o + 2] = az; linePos[o + 3] = bx; linePos[o + 4] = by; linePos[o + 5] = bz; n++;
    };
    for (let i = 0; i < count; i++) {
      const ax = pos[i * 3], ay = pos[i * 3 + 1], az = pos[i * 3 + 2];
      for (let j = i + 1; j < count; j++) {
        const dx = ax - pos[j * 3], dy = ay - pos[j * 3 + 1], dz = az - pos[j * 3 + 2];
        if (dx * dx + dy * dy + dz * dz < LINK * LINK) seg(ax, ay, az, pos[j * 3], pos[j * 3 + 1], pos[j * 3 + 2]);
      }
      const dx = ax - px, dy = ay - py;
      if (dx * dx + dy * dy < 7) seg(ax, ay, az, px, py, 0);
    }
    const g = lines.current.geometry;
    g.attributes.position.needsUpdate = true; g.setDrawRange(0, n * 2);
    pts.current.geometry.attributes.position.needsUpdate = true;
    group.current.rotation.y += (pointer.current.x * 0.08 - group.current.rotation.y) * 0.04;
    group.current.rotation.x += (-pointer.current.y * 0.05 - group.current.rotation.x) * 0.04;
  });

  return (
    <group ref={group}>
      <points ref={pts}>
        <bufferGeometry><bufferAttribute attach="attributes-position" count={count} array={pos} itemSize={3} usage={THREE.DynamicDrawUsage} /></bufferGeometry>
        <pointsMaterial size={0.07} color="#9dbaff" transparent opacity={0.9} sizeAttenuation depthWrite={false} />
      </points>
      <lineSegments ref={lines}>
        <bufferGeometry><bufferAttribute attach="attributes-position" count={maxLines * 2} array={linePos} itemSize={3} usage={THREE.DynamicDrawUsage} /></bufferGeometry>
        <lineBasicMaterial color="#3d7bff" transparent opacity={0.28} depthWrite={false} />
      </lineSegments>
    </group>
  );
}

export default function NetworkBackground({ opacity = 0.7 }) {
  const pointer = useRef({ x: 0, y: 0 });
  const reduce = typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const small = typeof window !== 'undefined' && window.innerWidth < 768;
  useEffect(() => {
    const move = (e) => { pointer.current.x = (e.clientX / window.innerWidth) * 2 - 1; pointer.current.y = -((e.clientY / window.innerHeight) * 2 - 1); };
    window.addEventListener('pointermove', move, { passive: true });
    return () => window.removeEventListener('pointermove', move);
  }, []);
  return (
    <div aria-hidden="true" className="pointer-events-none fixed inset-0 z-0" style={{ opacity }}>
      <Canvas dpr={[1, 1.5]} camera={{ position: [0, 0, 9], fov: 50 }} frameloop={reduce ? 'demand' : 'always'} gl={{ antialias: false, alpha: true, powerPreference: 'low-power' }}>
        <Network count={small ? 45 : 90} pointer={pointer} />
      </Canvas>
    </div>
  );
}
