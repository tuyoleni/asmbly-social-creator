export type V3 = [number, number, number];

export const FPS = 30;
export const DURATION = 63.15;

export const HALL_X = 0;
export const TRENCH_X = 50;
export const DORM_X = 100;
export const OFFICE_X = 150;

export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = (x: number) => {
  const c = clamp(x);
  return c * c * (3 - 2 * c);
};
export const lerp = (a: number, b: number, u: number) => a + (b - a) * u;
const lerp3 = (a: V3, b: V3, u: number): V3 => [lerp(a[0], b[0], u), lerp(a[1], b[1], u), lerp(a[2], b[2], u)];

export interface ShotDef {
  s: number;
  e: number;
  p0: V3;
  p1: V3;
  l0: V3;
  l1: V3;
  fov: number;
  fd?: number;
  ap?: number;
  shake?: number;
}

export const SHOTS: ShotDef[] = [
  // 0: Hook (0.00 - 6.07s) — Sunlit 1824 Paris Hall, Louis standing heroically at the front!
  { s: 0.00, e: 6.07, p0: [HALL_X - 0.35, 1.48, 3.65], p1: [HALL_X + 0.15, 1.42, 2.85], l0: [HALL_X + 0.0, 1.32, -0.2], l1: [HALL_X + 0.0, 1.35, -0.2], fov: 39, fd: 3.3, ap: 0.012 },
  // 1: 20-lb Giant Book (6.07 - 10.20s) — Louis struggling behind massive embossed leather book on desk!
  { s: 6.07, e: 10.20, p0: [HALL_X + 0.75, 1.56, 2.45], p1: [HALL_X + 0.35, 1.48, 1.95], l0: [HALL_X - 0.1, 1.25, -0.55], l1: [HALL_X - 0.05, 1.28, -0.55], fov: 38, fd: 2.7, ap: 0.014 },
  // 2: Could Not Write Back (10.20 - 15.49s) — Tight over-desk close-up on frustrated Louis + classmates!
  { s: 10.20, e: 15.49, p0: [HALL_X - 0.65, 1.54, 1.75], p1: [HALL_X - 0.15, 1.56, 1.45], l0: [HALL_X + 0.0, 1.44, -0.6], l1: [HALL_X + 0.0, 1.46, -0.6], fov: 36, fd: 2.2, ap: 0.016 },

  // 3: French Army Captain Night Trench (15.49 - 19.25s) — Moody dark trench with glowing match flame!
  { s: 15.49, e: 19.25, p0: [TRENCH_X - 0.6, 1.52, 3.35], p1: [TRENCH_X + 0.1, 1.48, 2.55], l0: [TRENCH_X + 0.0, 1.35, -0.4], l1: [TRENCH_X + 0.05, 1.38, -0.4], fov: 40, fd: 3.1, ap: 0.014 },
  // 4: Soldiers Poked 12 Dots (19.25 - 24.00s) — Close-up on Captain Barbier holding 12-dot cardboard in pitch darkness!
  { s: 19.25, e: 24.00, p0: [TRENCH_X + 0.45, 1.54, 1.85], p1: [TRENCH_X + 0.15, 1.52, 1.48], l0: [TRENCH_X + 0.05, 1.42, -0.55], l1: [TRENCH_X + 0.05, 1.44, -0.55], fov: 36, fd: 2.2, ap: 0.017 },

  // 5: 12 Dots Too Tall (24.00 - 28.71s) — Classroom demo: Captain & Louis both 100% inside frame!
  { s: 24.00, e: 28.71, p0: [HALL_X + 0.0, 1.48, 4.45], p1: [HALL_X + 0.0, 1.46, 3.95], l0: [HALL_X + 0.0, 1.38, -0.9], l1: [HALL_X + 0.0, 1.4, -1.0], fov: 41, fd: 4.6, ap: 0.011 },

  // 6: Midnight Dorm Breakthrough (28.71 - 34.78s) — Violet night dorm, warm amber lamp, Louis slicing 12 -> 6 dots!
  { s: 28.71, e: 34.78, p0: [DORM_X - 0.35, 1.5, 2.75], p1: [DORM_X + 0.05, 1.48, 2.25], l0: [DORM_X + 0.0, 1.35, -0.7], l1: [DORM_X + 0.0, 1.38, -0.8], fov: 38, fd: 2.9, ap: 0.013 },
  // 7: 6-Dot Grid Reveal (34.78 - 38.76s) — Centered close-up on beaming Louis!
  { s: 34.78, e: 38.76, p0: [DORM_X + 0.15, 1.52, 2.45], p1: [DORM_X + 0.0, 1.5, 2.05], l0: [DORM_X + 0.0, 1.44, -0.95], l1: [DORM_X + 0.0, 1.46, -0.95], fov: 37, fd: 2.9, ap: 0.014 },

  // 8: Students Loved It (38.76 - 41.03s) — Bright sunlit hall, Louis & classmates cheering!
  { s: 38.76, e: 41.03, p0: [HALL_X + 0.0, 1.45, 4.35], p1: [HALL_X + 0.0, 1.42, 3.85], l0: [HALL_X + 0.0, 1.32, -0.4], l1: [HALL_X + 0.0, 1.34, -0.4], fov: 41, fd: 4.1, ap: 0.011 },

  // 9: Director Hated It — BANNED 20 YEARS! (41.03 - 44.90s) — Mahogany office, green banker's lamp, giant red BANNED board!
  { s: 41.03, e: 44.90, p0: [OFFICE_X - 0.25, 1.5, 2.75], p1: [OFFICE_X + 0.0, 1.48, 2.25], l0: [OFFICE_X + 0.0, 1.42, -0.95], l1: [OFFICE_X + 0.0, 1.46, -0.95], fov: 38, fd: 3.1, ap: 0.014, shake: 0.07 },

  // 10: Under the Blanket Tent at Night (44.90 - 48.65s) — Students hiding under quilted blanket poking 6-dot notes!
  { s: 44.90, e: 48.65, p0: [DORM_X + 0.0, 1.38, 3.65], p1: [DORM_X + 0.0, 1.35, 3.05], l0: [DORM_X + 0.0, 1.24, -0.5], l1: [DORM_X + 0.0, 1.26, -0.5], fov: 42, fd: 3.4, ap: 0.012 },

  // 11: Passing Notes Across the Classroom in Total Silence (48.65 - 51.29s) — Both students + director + sliding 6-dot note 100% in frame!
  { s: 48.65, e: 51.29, p0: [HALL_X - 0.12, 1.52, 4.35], p1: [HALL_X + 0.15, 1.48, 3.85], l0: [HALL_X + 0.0, 1.24, -0.55], l1: [HALL_X + 0.0, 1.24, -0.55], fov: 41, fd: 4.1, ap: 0.011 },

  // 12: France Finally Unbans Braille — 1854 Official Decree (51.29 - 54.20s) — Full decree framed with clean margin!
  { s: 51.29, e: 54.20, p0: [OFFICE_X + 0.12, 2.42, 2.35], p1: [OFFICE_X + 0.0, 2.45, 1.75], l0: [OFFICE_X + 0.0, 2.45, -2.75], l1: [OFFICE_X + 0.0, 2.45, -2.75], fov: 39, fd: 4.5, ap: 0.008 },

  // 13: Real 3D Elevator Button Panel with Raised 6-Dot Braille Bumps (54.20 - 57.05s)
  { s: 54.20, e: 57.05, p0: [HALL_X + 0.12, 2.08, 3.85], p1: [HALL_X + 0.0, 2.05, 3.25], l0: [HALL_X + 0.0, 2.05, 0.35], l1: [HALL_X + 0.0, 2.05, 0.35], fov: 39, fd: 3.2, ap: 0.008 },

  // 14: 3D Medicine Box + Open Braille Book Close-Up (57.05 - 58.95s) — Full red-cross medicine box + open Braille book in frame!
  { s: 57.05, e: 58.95, p0: [HALL_X - 0.1, 1.92, 3.15], p1: [HALL_X + 0.08, 1.78, 2.65], l0: [HALL_X + 0.0, 1.02, 0.05], l1: [HALL_X + 0.0, 1.02, 0.05], fov: 39, fd: 2.9, ap: 0.009 },

  // 15: Sunlit Classroom — Raised-dot alphabet for blind readers (58.95 - 61.00s)
  { s: 58.95, e: 61.00, p0: [HALL_X + 0.2, 1.48, 4.35], p1: [HALL_X + 0.0, 1.44, 3.75], l0: [HALL_X + 0.0, 1.35, -0.3], l1: [HALL_X + 0.0, 1.35, -0.3], fov: 41, fd: 4.0, ap: 0.011 },

  // 16: Iconic Closer (61.00 - 63.15s) — Slow proud hero push-in on 15-year-old Louis!
  { s: 61.00, e: 63.15, p0: [HALL_X + 0.0, 1.46, 3.25], p1: [HALL_X + 0.0, 1.48, 2.65], l0: [HALL_X + 0.0, 1.4, -0.2], l1: [HALL_X + 0.0, 1.42, -0.2], fov: 38, fd: 3.0, ap: 0.013 },
];

export function shotNo(t: number): number {
  for (let i = 0; i < SHOTS.length; i++) {
    if (t < SHOTS[i].e) return i;
  }
  return SHOTS.length - 1;
}

export function shotStart(t: number): number {
  return SHOTS[shotNo(t)].s;
}

export function camAt(t: number) {
  const sh = SHOTS[shotNo(t)];
  const u = smooth((t - sh.s) / Math.max(0.01, sh.e - sh.s));
  const p = lerp3(sh.p0, sh.p1, u);
  const l = lerp3(sh.l0, sh.l1, u);
  // Impact shake on red BANNED stamp slam at 43.12s!
  if (sh.shake && t >= 43.05 && t <= 43.65) {
    const pulse = Math.sin(t * 48) * Math.exp(-(t - 43.05) * 6);
    p[0] += pulse * sh.shake;
    p[1] += Math.abs(pulse) * sh.shake * 0.7;
  }
  return { p, l, f: sh.fov, r: 0, near: 0.2, fd: sh.fd ?? 3.0, ap: sh.ap ?? 0.014 };
}

export function setOf(n: number): 'hall' | 'trench' | 'dorm' | 'office' {
  if (n === 3 || n === 4) return 'trench';
  if (n === 6 || n === 7 || n === 10) return 'dorm';
  if (n === 9 || n === 12) return 'office';
  return 'hall';
}

export function palette(t: number) {
  const s = setOf(shotNo(t));
  if (s === 'trench') {
    return {
      fog: '#0B1020', fogNear: 6, fogFar: 24,
      hemiTop: '#334E7A', hemiBot: '#1A1328', hemi: 0.5,
      sun: '#60A5FA', sunI: 0.45, amb: '#141B30', ambI: 0.48, exp: 1.04, bloom: 0.16,
    };
  }
  if (s === 'dorm') {
    return {
      fog: '#12152B', fogNear: 7, fogFar: 26,
      hemiTop: '#4A5B91', hemiBot: '#241838', hemi: 0.58,
      sun: '#818CF8', sunI: 0.5, amb: '#1C1E3A', ambI: 0.52, exp: 1.03, bloom: 0.16,
    };
  }
  if (s === 'office') {
    return {
      fog: '#241614', fogNear: 8, fogFar: 28,
      hemiTop: '#FFE0B5', hemiBot: '#341D1B', hemi: 0.78,
      sun: '#FFD099', sunI: 1.05, amb: '#422823', ambI: 0.6, exp: 1.04, bloom: 0.22,
    };
  }
  // Sunlit 1824 Paris Royal Institute Classroom
  return {
    fog: '#E8DAC2', fogNear: 12, fogFar: 38,
    hemiTop: '#FFF5DF', hemiBot: '#7A5638', hemi: 0.98,
    sun: '#FFE3AC', sunI: 1.65, amb: '#B89872', ambI: 0.72, exp: 1.04, bloom: 0.18,
  };
}

export function sunDir(t: number): V3 {
  const s = setOf(shotNo(t));
  if (s === 'trench') return [-0.4, 0.8, -0.4];
  if (s === 'dorm') return [-0.5, 0.65, -0.5];
  return [-0.68, 0.62, 0.38];
}
