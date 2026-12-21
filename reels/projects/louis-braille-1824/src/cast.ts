// ACTING.md choreography for Louis Braille (1824) — 1-frame snap mood changes on exact trigger words, mouth still under narration!
import { CharSpec } from './draw';
import { LOUIS, CAPTAIN, DIRECTOR, CLASSMATE_A, CLASSMATE_B } from './chars';
import { V3, shotNo, HALL_X, TRENCH_X, DORM_X, OFFICE_X } from './cues';

export interface Actor {
  id: string;
  pos: V3;
  s?: number;
  pivot?: number;
  roll?: number;
  noShadow?: boolean;
  spec: CharSpec;
}

// ACTING.md mood presets mapped to draw.ts CharSpec properties
const MOOD = {
  beaming:   { eyes: 'dot' as const,  mouth: 'grin' as const,     brow: -0.30, headRot: -0.10, headDY: -3, blush: true },
  proud:     { eyes: 'half' as const, mouth: 'grin' as const,     brow: -0.22, headRot: 0.12,  headDY: -4 },
  focus:     { eyes: 'half' as const, mouth: 'line' as const,     brow: 0.35,  headRot: -0.06, headDY: 4 },
  worried:   { eyes: 'dot' as const,  mouth: 'line' as const,     brow: -0.45, headRot: 0.12,  headDY: 4, sweat: true },
  defeated:  { eyes: 'half' as const, mouth: 'squiggle' as const, brow: -0.55, headRot: 0.18,  headDY: 8, sweat: true },
  alarm:     { eyes: 'ring' as const, mouth: 'o' as const,        brow: -0.45, headRot: -0.08, headDY: -4 },
  shock:     { eyes: 'ring' as const, mouth: 'open' as const,     brow: -0.65, headRot: -0.16, headDY: -6, sweat: true },
  suspicion: { eyes: 'dot' as const,  mouth: 'line' as const,     brow: 0.22,  headRot: -0.04, headDY: 0 },
  smug:      { eyes: 'half' as const, mouth: 'smirk' as const,    brow: 0.24,  headRot: -0.12, headDY: -2 },
  scowl:     { eyes: 'half' as const, mouth: 'squiggle' as const, brow: 0.62,  headRot: 0.12,  headDY: 5 },
  outrage:   { eyes: 'ring' as const, mouth: 'open' as const,     brow: 0.70,  headRot: -0.18, headDY: -5 },
};

export function castAt(t: number, _cam?: V3): Actor[] {
  const n = shotNo(t);
  const actors: Actor[] = [];

  // S00 (0.00 - 6.07s): Hook — Hero Louis in sunlit 1824 Paris Hall (beaming -> alarm on "banned" at 2.6s!)
  if (n === 0) {
    const bannedHit = t > 2.3 && t < 4.5;
    actors.push(
      {
        id: 'louis',
        pos: [HALL_X + 0.0, 0, -0.2],
        s: 0.92,
        spec: {
          ...LOUIS,
          ...(bannedHit ? MOOD.alarm : MOOD.proud),
          armL: bannedHit ? -0.9 : 0.25,
          armR: bannedHit ? -0.9 : -0.35,
          look: 0.2,
        },
      },
      { id: 'cA', pos: [HALL_X - 1.55, 0, -1.15], s: 0.78, spec: { ...CLASSMATE_A, ...MOOD.beaming, look: 0.5 } },
      { id: 'cB', pos: [HALL_X + 1.55, 0, -1.15], s: 0.78, spec: { ...CLASSMATE_B, ...MOOD.beaming, look: -0.5 } }
    );
  }
  // S01 (6.07 - 10.20s): Giant 20-pound book on Louis's desk
  else if (n === 1) {
    actors.push({
      id: 'louis',
      pos: [HALL_X - 0.1, 0, -0.78],
      s: 0.9,
      spec: { ...LOUIS, ...(t > 8.4 ? MOOD.defeated : MOOD.worried), armL: -0.3, armR: -0.3, look: 0.1 },
    });
  }
  // S02 (10.20 - 15.49s): Close-up on frustrated Louis ("could not write a single word back")
  else if (n === 2) {
    actors.push({
      id: 'louis',
      pos: [HALL_X + 0.0, 0, -0.65],
      s: 0.92,
      spec: { ...LOUIS, ...(t > 13.3 ? MOOD.defeated : MOOD.worried), armL: 0.4, armR: 0.4, look: -0.15 },
    });
  }
  // S03 (15.49 - 19.25s): Pitch-black 1824 Military Trench — Captain Barbier with glowing match!
  else if (n === 3) {
    actors.push({
      id: 'captain',
      pos: [TRENCH_X + 0.0, 0, -0.4],
      s: 0.94,
      spec: { ...CAPTAIN, ...(t > 18.2 ? MOOD.alarm : MOOD.suspicion), armR: -1.1, armL: 0.2, look: 0.4 },
    });
  }
  // S04 (19.25 - 24.00s): Trench Close-Up — Captain poking 12 dots in darkness!
  else if (n === 4) {
    actors.push({
      id: 'captain',
      pos: [TRENCH_X + 0.05, 0, -0.55],
      s: 0.94,
      spec: { ...CAPTAIN, ...(t > 21.8 ? MOOD.alarm : MOOD.focus), armR: -0.6, armL: -0.4, look: 0.25 },
    });
  }
  // S05 (24.00 - 28.71s): Classroom 12-dot demo — Captain & Louis baffled ("even the army gave up")
  else if (n === 5) {
    actors.push(
      {
        id: 'captain',
        pos: [HALL_X - 0.65, 0, -0.8],
        s: 0.92,
        spec: { ...CAPTAIN, ...(t > 27.3 ? MOOD.defeated : MOOD.worried), armR: -0.8, look: 0.5 },
      },
      {
        id: 'louis',
        pos: [HALL_X + 0.65, 0, -0.8],
        s: 0.88,
        spec: { ...LOUIS, ...MOOD.worried, armL: -0.5, armR: 0.3, look: -0.5 },
      }
    );
  }
  // S06 (28.71 - 34.78s): Midnight Dorm — Louis slicing 12 dots -> 6 dots!
  else if (n === 6) {
    const eureka = t > 32.6;
    actors.push({
      id: 'louis',
      pos: [DORM_X + 0.0, 0, -0.95],
      s: 0.92,
      spec: {
        ...LOUIS,
        ...(eureka ? MOOD.beaming : MOOD.focus),
        armL: eureka ? -1.1 : -0.35,
        armR: eureka ? -1.1 : -0.45,
        look: 0.1,
      },
    });
  }
  // S07 (34.78 - 38.76s): Midnight Dorm Close-Up — Louis proudly centered!
  else if (n === 7) {
    actors.push({
      id: 'louis',
      pos: [DORM_X + 0.0, 0, -0.95],
      s: 0.92,
      spec: { ...LOUIS, ...MOOD.proud, armR: -0.85, look: 0.2 },
    });
  }
  // S08 (38.76 - 41.03s): Students loved it!
  else if (n === 8) {
    actors.push(
      { id: 'louis', pos: [HALL_X + 0.0, 0, -0.3], s: 0.9, spec: { ...LOUIS, ...MOOD.beaming, armL: -1.1, armR: -1.1, look: 0.1 } },
      { id: 'cA', pos: [HALL_X - 0.85, 0, -0.75], s: 0.82, spec: { ...CLASSMATE_A, ...MOOD.beaming, armL: -1.0, armR: -1.0, look: 0.4 } },
      { id: 'cB', pos: [HALL_X + 0.85, 0, -0.75], s: 0.82, spec: { ...CLASSMATE_B, ...MOOD.beaming, armL: -1.0, armR: -1.0, look: -0.4 } }
    );
  }
  // S09 (41.03 - 44.90s): Director's Mahogany Office — BANNED 20 YEARS!
  else if (n === 9) {
    const slam = t >= 43.05;
    actors.push({
      id: 'director',
      pos: [OFFICE_X + 0.0, 0, -1.05],
      s: 0.96,
      spec: {
        ...DIRECTOR,
        ...(slam ? MOOD.outrage : MOOD.scowl),
        armL: slam ? -1.2 : 0.25,
        armR: slam ? -0.35 : -0.9,
        look: 0.05,
      },
    });
  }
  // S10 (44.90 - 48.65s): Under the Blanket Tent at Night — Louis & Classmate poking 6-dot notes!
  else if (n === 10) {
    const dart = Math.sin(t * 4.5) > 0 ? 0.65 : -0.65;
    actors.push(
      {
        id: 'louis',
        pos: [DORM_X - 0.46, 0, -0.65],
        s: 0.85,
        spec: { ...LOUIS, ...(t > 47.0 ? MOOD.smug : MOOD.suspicion), armR: -0.4, look: dart },
      },
      {
        id: 'cB',
        pos: [DORM_X + 0.46, 0, -0.65],
        s: 0.83,
        spec: { ...CLASSMATE_B, ...MOOD.beaming, armL: -0.45, look: -0.4 },
      }
    );
  }
  // S11 (48.65 - 51.29s): Passing secret 6-dot notes across the classroom in total silence!
  else if (n === 11) {
    actors.push(
      {
        id: 'louis',
        pos: [HALL_X - 0.72, 0, -0.58],
        s: 0.88,
        spec: { ...LOUIS, ...MOOD.smug, armR: -0.55, armL: 0.25, look: 0.55 },
      },
      {
        id: 'cA',
        pos: [HALL_X + 0.72, 0, -0.58],
        s: 0.86,
        spec: { ...CLASSMATE_A, ...MOOD.beaming, armL: -0.55, armR: 0.25, look: -0.55 },
      },
      {
        id: 'director',
        pos: [HALL_X + 0.05, 0, -2.05],
        s: 0.86,
        spec: { ...DIRECTOR, ...MOOD.suspicion, armL: 0.3, armR: 0.3, look: 0.6 },
      }
    );
  }
  // S12 (51.29 - 54.20s): France Finally Unbans Braille (1854 Official Decree close-up)
  // S13 (54.20 - 57.05s): 3D Elevator Button Panel with Raised 6-Dot Braille Bumps
  // S14 (57.05 - 58.95s): 3D Medicine Box + Open Braille Book Close-Up
  else if (n === 12 || n === 13 || n === 14) {
    return [];
  }
  // S15 (58.95 - 61.00s): Sunlit classroom — Raised-dot alphabet for blind readers!
  else if (n === 15) {
    actors.push(
      { id: 'louis', pos: [HALL_X + 0.0, 0, -0.2], s: 0.92, spec: { ...LOUIS, ...MOOD.beaming, armL: -0.4, armR: -0.4, look: 0.1 } },
      { id: 'cA', pos: [HALL_X - 1.35, 0, -0.95], s: 0.82, spec: { ...CLASSMATE_A, ...MOOD.proud, look: 0.45 } },
      { id: 'cB', pos: [HALL_X + 1.35, 0, -0.95], s: 0.82, spec: { ...CLASSMATE_B, ...MOOD.proud, look: -0.45 } }
    );
  }
  // S16 (61.00 - 63.15s): Iconic Hero Push-In Closer!
  else {
    actors.push({
      id: 'louis',
      pos: [HALL_X + 0.0, 0, -0.2],
      s: 0.94,
      spec: { ...LOUIS, ...MOOD.proud, armL: 0.2, armR: -0.3, look: 0.12 },
    });
  }

  return actors;
}
