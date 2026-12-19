import { useEffect, useRef } from 'react';
import * as THREE from 'three';

/** Rotating 3D shield. Red "threats" fly in from all sides and are turned away at the shield's edge. */
export default function Shield3D({ className = '' }) {
  const ref = useRef(null);

  useEffect(() => {
    const el = ref.current;
    if (!el) return undefined;
    const reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let renderer;
    try { renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true }); } catch { return undefined; }
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    el.appendChild(renderer.domElement);
    renderer.domElement.style.display = 'block';

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(38, 1, 0.1, 100);
    camera.position.set(0, 0, 10);
    scene.add(new THREE.AmbientLight(0xffffff, 0.9));
    const key = new THREE.DirectionalLight(0xffffff, 2.2); key.position.set(4, 5, 6); scene.add(key);
    const rim = new THREE.PointLight(0x4d86ff, 90, 22); rim.position.set(-5, -2, 3); scene.add(rim);

    const disposables = [];
    const track = (o) => { disposables.push(o); return o; };

    // Shield body
    const s = new THREE.Shape();
    s.moveTo(0, 1.9); s.lineTo(1.5, 1.35); s.lineTo(1.5, 0.2);
    s.bezierCurveTo(1.5, -1.0, 0.8, -1.8, 0, -2.2);
    s.bezierCurveTo(-0.8, -1.8, -1.5, -1.0, -1.5, 0.2);
    s.lineTo(-1.5, 1.35); s.closePath();
    const geo = track(new THREE.ExtrudeGeometry(s, { depth: 0.5, bevelEnabled: true, bevelThickness: 0.1, bevelSize: 0.1, bevelSegments: 4, curveSegments: 28 }));
    geo.center();
    const body = new THREE.Mesh(geo, track(new THREE.MeshStandardMaterial({ color: 0x0b1f4d, metalness: 0.85, roughness: 0.22, emissive: 0x0a2a78, emissiveIntensity: 0.35 })));
    const edges = new THREE.LineSegments(track(new THREE.EdgesGeometry(geo, 35)), track(new THREE.LineBasicMaterial({ color: 0x86a9ff })));
    const checkGeo = track(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([new THREE.Vector3(-0.62, 0.05, 0), new THREE.Vector3(-0.18, -0.45, 0), new THREE.Vector3(0.72, 0.55, 0)]), 32, 0.12, 10));
    const check = new THREE.Mesh(checkGeo, track(new THREE.MeshStandardMaterial({ color: 0xbcd0ff, emissive: 0x4d86ff, emissiveIntensity: 1.1, roughness: 0.3 })));
    check.position.z = 0.46;
    const shield = new THREE.Group(); shield.add(body, edges, check); scene.add(shield);

    // Soft blue halo behind the shield
    const hc = document.createElement('canvas'); hc.width = hc.height = 128;
    const hg = hc.getContext('2d'); const grad = hg.createRadialGradient(64, 64, 4, 64, 64, 64);
    grad.addColorStop(0, 'rgba(77,134,255,0.75)'); grad.addColorStop(1, 'rgba(77,134,255,0)'); hg.fillStyle = grad; hg.fillRect(0, 0, 128, 128);
    const halo = new THREE.Sprite(track(new THREE.SpriteMaterial({ map: track(new THREE.CanvasTexture(hc)), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })));
    halo.scale.set(6.4, 6.4, 1); halo.position.z = -1.5; scene.add(halo);

    // Orbit rings
    const rings = [];
    [3.0, 3.7].forEach((r, i) => {
      const ring = new THREE.Mesh(track(new THREE.TorusGeometry(r, 0.012, 8, 160)), track(new THREE.MeshBasicMaterial({ color: 0x4d86ff, transparent: true, opacity: 0.55 })));
      ring.rotation.x = Math.PI / 2.3 + i * 0.5; ring.rotation.y = i * 0.7; scene.add(ring); rings.push(ring);
    });

    // Threats
    const threatGeo = track(new THREE.OctahedronGeometry(0.17));
    const threats = Array.from({ length: 16 }, (_, i) => {
      const m = new THREE.Mesh(threatGeo, track(new THREE.MeshStandardMaterial({ color: 0xd33f33, emissive: 0x8c1d18, emissiveIntensity: 0.6, roughness: 0.4 })));
      scene.add(m);
      return { m, a: (i / 16) * Math.PI * 2, tilt: (Math.random() - 0.5) * 1.6, speed: 0.25 + Math.random() * 0.3, phase: Math.random() * 6.28 };
    });

    const pointer = { x: 0, y: 0 };
    const onMove = (e) => {
      const r = el.getBoundingClientRect();
      pointer.x = ((e.clientX - r.left) / r.width - 0.5) * 2;
      pointer.y = ((e.clientY - r.top) / r.height - 0.5) * 2;
    };
    window.addEventListener('pointermove', onMove, { passive: true });

    const resize = () => {
      const w = el.clientWidth || 400, h = el.clientHeight || 400;
      renderer.setSize(w, h, false); renderer.domElement.style.width = '100%'; renderer.domElement.style.height = '100%';
      camera.aspect = w / h; camera.updateProjectionMatrix();
    };
    const ro = new ResizeObserver(resize); ro.observe(el); resize();

    const clock = new THREE.Clock();
    let raf = 0;
    const frame = () => {
      const t = clock.getElapsedTime();
      shield.rotation.y += (Math.sin(t * 0.6) * 0.55 + pointer.x * 0.5 - shield.rotation.y) * 0.05;
      shield.rotation.x += (pointer.y * 0.25 - shield.rotation.x) * 0.05;
      shield.position.y = Math.sin(t * 1.2) * 0.08;
      rings.forEach((r, i) => { r.rotation.z = t * (0.12 + i * 0.07); });
      threats.forEach((o) => {
        const ang = o.a + t * o.speed;
        const approach = (Math.sin(t * o.speed * 1.6 + o.phase) + 1) / 2;       // 0 = far, 1 = at the shield
        const r = 4.6 - approach * 2.1;
        o.m.position.set(Math.cos(ang) * r, Math.sin(ang * 0.8 + o.tilt) * 2.1 * (1 - approach * 0.35), Math.sin(ang) * r * 0.55);
        o.m.rotation.x += 0.03; o.m.rotation.y += 0.04;
        const s2 = 1 + (approach > 0.92 ? (approach - 0.92) * 9 : 0);               // flash as it is turned away
        o.m.scale.setScalar(s2);
      });
      renderer.render(scene, camera);
      raf = requestAnimationFrame(frame);
    };
    if (reduce) { shield.rotation.y = 0.35; frame(); cancelAnimationFrame(raf); } else { frame(); }

    return () => {
      cancelAnimationFrame(raf); ro.disconnect(); window.removeEventListener('pointermove', onMove);
      disposables.forEach((d) => d.dispose?.()); renderer.dispose();
      if (renderer.domElement.parentNode === el) el.removeChild(renderer.domElement);
    };
  }, []);

  return <div ref={ref} className={className} role="img" aria-label="Animated 3D shield turning away incoming threats" />;
}
