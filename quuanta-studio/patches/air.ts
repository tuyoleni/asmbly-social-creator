// The air between things. Without it every object stands out sharp and new, like a toy on a table. With it, what is far
// melts into the sky, mist or dust hangs low and drifts, bright things glow, and everything has a shadow where it touches the ground.
import * as THREE from 'three';
import type { Weather } from './climate';
import { ct } from './core';

export type { Weather } from './climate';
type Light = 'day' | 'dusk' | 'night';
type Place = { name: string; tags?: string[]; inside?: boolean; sky: [string, string]; haze?: { color: string } };
// reach: metres until the air has eaten about two thirds of a thing. most: how much it may eat. low: how thick the drifting banks are.
const KIND: Record<Weather, { reach: number; most: number; low: number; tint: string; mix: number }> = { clear: { reach: 75, most: 0.82, low: 0.1, tint: '#FFFFFF', mix: 0.12 }, mist: { reach: 40, most: 0.88, low: 0.34, tint: '#EEF3F4', mix: 0.42 }, dust: { reach: 46, most: 0.88, low: 0.28, tint: '#EBCB98', mix: 0.45 }, smog: { reach: 46, most: 0.86, low: 0.2, tint: '#DDD2C4', mix: 0.4 }, rain: { reach: 26, most: 0.92, low: 0.3, tint: '#A9B4BC', mix: 0.75 }, storm: { reach: 17, most: 0.95, low: 0.42, tint: '#7E8A96', mix: 0.85 }, snow: { reach: 24, most: 0.95, low: 0.3, tint: '#E6ECF2', mix: 0.75 } };
const wet = (w: Weather) => w === 'rain' || w === 'storm' || w === 'snow';
/** The colour far things fade to. The sky ends in the same colour, so there is no hard edge between them. */
export const airColor = (p: Place, w: Weather, light: Light) => { const k = KIND[w], c = new THREE.Color(p.sky[1]).lerp(new THREE.Color(p.haze?.color ?? p.sky[1]), 0.35); return c.lerp(new THREE.Color(k.tint).multiplyScalar(light === 'night' ? 0.12 : light === 'dusk' ? 0.72 : 1), light === 'day' ? k.mix : k.mix * 0.45); };
/** Rain and snow close the sky. */
export const airSky = (p: Place, w: Weather, light: Light): [string, string] => { const c = '#' + airColor(p, w, light).getHexString(); return [wet(w) ? '#' + new THREE.Color(p.sky[0]).lerp(airColor(p, w, light), 0.72).multiplyScalar(w === 'storm' ? 0.6 : 0.86).getHexString() : p.sky[0], p.inside ? p.sky[1] : c]; };

// Fog that starts right behind the people, lies thicker near the ground, and never wipes a mountain out completely.
let set = false; const uY = '\n#ifdef USE_FOG\n varying float vFogY;\n#endif\n';
const thicken = () => { if (set) return; set = true; const C = THREE.ShaderChunk as Record<string, string>;
  C.fog_pars_vertex += uY; C.fog_pars_fragment += uY; C.fog_vertex += '\n#ifdef USE_FOG\n vFogY = (inverse(viewMatrix) * mvPosition).y;\n#endif\n';
  C.fog_fragment = `#ifdef USE_FOG
 float fogGo = max(0., vFogDepth - fogNear) / 100., fogLow = exp(-max(0., vFogY) * .16), fogMost = fract(fogFar), fogThin = floor(fogFar);
 float fogFactor = min(fogMost, 1. - exp(-fogGo * 100. / fogThin * mix(.72, 1.5, fogLow)));
 gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, fogFactor);
#endif`; };
export const fogOf = (p: Place, w: Weather, light: Light, from: number, thick: number) => { if (thick <= 0) return null; thicken(); const k = KIND[w], reach = Math.max(4, Math.round((p.inside ? 34 : k.reach * (light === 'day' ? 1 : 0.82)) / thick)); return new THREE.Fog(airColor(p, w, light), from, reach + Math.min(0.97, p.inside ? 0.3 : k.most)); };

const bank = () => ct('air_bank', 1024, 256, (g, r) => { g.clearRect(0, 0, 1024, 256); for (let i = 0; i < 90; i++) { const x = 120 + r() * 784, y = 96 + r() * 90, a = 40 + r() * 100, e = g.createRadialGradient(0, 0, 0, 0, 0, a); e.addColorStop(0, `rgba(255,255,255,${0.05 + r() * 0.09})`); e.addColorStop(1, 'rgba(255,255,255,0)'); g.save(); g.translate(x, y); g.scale(1, 0.55); g.fillStyle = e; g.fillRect(-a, -a, a * 2, a * 2); g.restore(); } });
const glow = () => ct('air_glow', 256, 256, (g) => { const e = g.createRadialGradient(128, 128, 0, 128, 128, 128); e.addColorStop(0, 'rgba(255,255,255,1)'); e.addColorStop(0.4, 'rgba(255,255,255,.42)'); e.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = e; g.fillRect(0, 0, 256, 256); });
/** Banks of mist or dust that drift through at different distances, and light in the sky behind them. put(sideways, away) gives a place. */
export const banks = (home: THREE.Object3D, p: Place, w: Weather, light: Light, thick: number, wind: number, turn: number, put: (x: number, away: number) => THREE.Vector3) => {
  if (thick <= 0) return () => {}; const k = KIND[w], c = airColor(p, w, light).lerp(new THREE.Color(light === 'night' ? '#8FA6DC' : light === 'dusk' ? '#FFD9B0' : '#FFFFFF'), light === 'night' ? 0.25 : 0.4), L: { m: THREE.Mesh; x: number; z: number; y: number; v: number; wide: number }[] = [];
  const far = p.inside ? [1.6, 3] : [1.8, 3.6, 6.5, 11, 18, 30, 48];
  far.forEach((z, i) => { for (const side of [0, 1]) { const wide = 7 + z * 1.5, m = new THREE.Mesh(new THREE.PlaneGeometry(wide, wide * (p.inside ? 0.3 : 0.2)), new THREE.MeshBasicMaterial({ map: bank(), color: c, transparent: true, depthWrite: false, toneMapped: false, fog: false, opacity: Math.min(0.95, (p.inside ? 0.12 : k.low * (0.75 + i * 0.16)) * thick * (light === 'night' ? 0.62 : 1)) })); m.rotation.y = turn; m.renderOrder = 4; m.userData.keep = true; home.add(m); L.push({ m, x: (side - 0.5) * wide * 0.9 + Math.sin(i * 2.7 + side) * wide * 0.3, z: z + side * 0.4, y: wide * (0.045 + 0.02 * side), v: (0.1 + 0.05 * side) * (0.3 + wind) * (i % 3 === 1 ? 1 : 1.5), wide }); } });
  if (!p.inside && light !== 'night' && !wet(w)) { const m = new THREE.Mesh(new THREE.PlaneGeometry(130, 62), new THREE.MeshBasicMaterial({ map: glow(), color: light === 'dusk' ? '#FFB067' : '#FFF4D8', transparent: true, depthWrite: false, toneMapped: false, fog: false, blending: THREE.AdditiveBlending, opacity: light === 'dusk' ? 0.42 : 0.24 })); m.position.copy(put(-14, 70)).setY(5); m.rotation.y = turn; m.renderOrder = 2; home.add(m); }
  return (t: number) => { for (const b of L) { const x = ((b.x + b.v * t + b.wide) % (b.wide * 2)) - b.wide; b.m.position.copy(put(x, b.z)).setY(b.y + 0.03 * Math.sin(t * 0.5 + b.z)); } };
};
/** A soft dark patch where each thing meets the ground. Things without one float. */
export const footing = (root: THREE.Object3D, night: boolean) => {
  const at: THREE.Matrix4[] = [], b = new THREE.Box3(), z = new THREE.Vector3(), c = new THREE.Vector3(); root.updateWorldMatrix(true, true);
  root.traverse((o) => { const use = o.userData.item as string | undefined; if (!use || !o.visible || use === 'room') return; b.setFromObject(o); if (b.isEmpty() || b.min.y > 0.45 || b.min.y < -1.5) return; b.getSize(z); b.getCenter(c); if (Math.max(z.x, z.z) > 40 || z.y < 0.05) return; const thin = /tree|palm|lamp|light|pole|sign|umbrella|flag/.test(use) ? 0.3 : 1; at.push(new THREE.Matrix4().compose(new THREE.Vector3(c.x, Math.max(0, b.min.y) + 0.034, c.z), new THREE.Quaternion().setFromEuler(new THREE.Euler(-Math.PI / 2, 0, 0)), new THREE.Vector3((z.x * thin + Math.min(1.1, 0.24 + z.y * 0.2)) * 1.12, (z.z * thin + Math.min(1.1, 0.24 + z.y * 0.2)) * 1.12, 1))); });
  if (!at.length) return null; const map = ct('air_foot', 256, 256, (g) => { g.clearRect(0, 0, 256, 256); g.filter = 'blur(18px)'; g.fillStyle = '#FFFFFF'; g.beginPath(); g.roundRect(44, 44, 168, 168, 40); g.fill(); g.filter = 'none'; }), m = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map, color: night ? '#04060E' : '#1C120C', transparent: true, opacity: night ? 0.55 : 0.46, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), at.length);
  at.forEach((q, i) => m.setMatrixAt(i, q)); m.frustumCulled = false; m.renderOrder = 2; return m;
};

type Pen = OffscreenCanvasRenderingContext2D;
const rnd = (i: number) => { const v = Math.sin(i * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); };
let small: OffscreenCanvas | null = null, small2: OffscreenCanvas | null = null;
/** Lamps, sky, gold and wet things glow a little past their edge, as they do through a real lens. */
export const bloom = (g: Pen, from: OffscreenCanvas, k: number, light: Light) => {
  if (k <= 0) return; const w = Math.round(from.width / 6), h = Math.round(from.height / 6); if (!small || small.width !== w || small.height !== h) { small = new OffscreenCanvas(w, h); small2 = new OffscreenCanvas(w, h); } const s = small.getContext('2d')!, s2 = small2!.getContext('2d')!; s.globalCompositeOperation = 'copy'; s.filter = light === 'night' ? 'brightness(.66) contrast(3.6) saturate(1.1)' : 'brightness(.62) contrast(3.4) saturate(1.3)'; s.drawImage(from, 0, 0, w, h); s.filter = 'none';
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'screen'; for (const [r, a] of [[0.008, 0.24], [0.034, 0.3]]) { s2.globalCompositeOperation = 'copy'; s2.filter = `blur(${(w * r).toFixed(1)}px)`; s2.drawImage(small, 0, 0, w, h); s2.filter = 'none'; g.globalAlpha = Math.min(1, a * k * (light === 'night' ? 1.05 : light === 'dusk' ? 0.95 : 0.7)); g.drawImage(small2!, 0, 0, from.width, from.height); } g.restore();
};
/** Rain, a storm or snow in front of the picture: far drops small and pale, near ones big and soft. */
export const falling = (g: Pen, w: number, h: number, kind: Weather, t: number, wind: number, seed: number, night = false) => {
  if (!wet(kind)) return; g.save(); g.setTransform(1, 0, 0, 1, 0, 0); const hard = kind === 'storm' ? 1.6 : 1, lean = 0.1 + 0.12 * wind * hard;
  if (kind === 'snow') { for (let i = 0; i < 340; i++) { const near = i % 17 === 0, v = rnd(i * 3 + 1), r = w * (near ? 0.012 + 0.008 * v : 0.0034 + 0.005 * v), x = ((((rnd(i + seed) + t * 0.05 * wind * (0.5 + v) + 0.02 * Math.sin(t * 1.3 + i)) % 1.1) + 1.1) % 1.1 - 0.05) * w, y = ((rnd(i * 7) + t * (near ? 0.3 : 0.1 + 0.1 * v)) % 1.1 - 0.05) * h, e = g.createRadialGradient(x, y, 0, x, y, r); e.addColorStop(0, `rgba(255,255,255,${near ? 0.5 : 0.9})`); e.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = e; g.fillRect(x - r, y - r, r * 2, r * 2); } g.restore(); return; }
  g.globalCompositeOperation = 'multiply'; g.fillStyle = night ? '#E2E8F4' : kind === 'storm' ? '#A4AEBE' : '#C8D0D8'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'source-over'; g.lineCap = 'round';
  for (let i = 0; i < 190 * hard; i++) { const near = i % 11 === 0, v = rnd(i * 5 + 2), long = h * (near ? 0.085 : 0.026 + 0.02 * v), y = ((rnd(i * 9 + seed) + t * (near ? 2.6 : 1.5 + 0.5 * v)) % 1.15 - 0.1) * h, x = (rnd(i + Math.floor(rnd(i * 9 + seed) + t * 1.5) * 17) * 1.2 - 0.1) * w - lean * (y - h / 2) * 0.3; g.strokeStyle = `rgba(226,236,246,${near ? 0.2 : 0.24 + 0.2 * v})`; g.lineWidth = near ? w * 0.0034 : w * 0.0015; g.beginPath(); g.moveTo(x, y); g.lineTo(x - lean * long, y + long); g.stroke(); }
  for (let i = 0; i < 46 * hard; i++) { const q = (t * 2.7 + rnd(i)) % 1, n = Math.floor(t * 2.7 + rnd(i)), x = rnd(i * 13 + n * 7) * w, d = rnd(i * 3 + n * 11), y = h * (0.62 + 0.38 * d), r = w * (0.006 + 0.022 * d) * (0.3 + q); g.strokeStyle = `rgba(232,240,248,${0.5 * (1 - q)})`; g.lineWidth = w * 0.0018; g.beginPath(); g.ellipse(x, y, r, r * 0.3, 0, 0, 7); g.stroke(); }
  if (kind === 'storm') { const n = Math.floor(t / 2.7), q = t - n * 2.7 - rnd(n + seed) * 1.6; if (q > 0 && q < 0.34) { g.globalCompositeOperation = 'screen'; g.fillStyle = `rgba(214,226,255,${(q < 0.07 ? 0.62 : q < 0.12 ? 0.12 : 0.5 * (1 - (q - 0.12) / 0.22)).toFixed(3)})`; g.fillRect(0, 0, w, h); } } g.restore();
};
