// Cast for "Louis Braille (1824): The 15-Year-Old Banned by His Own School"
// Hero marker: Louis wears Asmbly Royal Blue (#2563EB). Nobody else wears bright blue.
import { CharSpec } from './draw';

const BASE = {
  eyes: 'half',
  mouth: 'line',
  brow: 0,
  armL: 0.25,
  armR: 0.25,
  legL: 0.04,
  legR: -0.04,
  bendL: 22,
  bendR: 22,
} as const;

// Lead: 15-year-old Louis Braille in Asmbly Royal Blue jacket
export const LOUIS: CharSpec = {
  ...BASE,
  coat: '#2563EB',
  trousers: '#1E293B',
  accent: '#DBEAFE',
  outfit: 'cadet',
  hairCol: '#3A261B',
  boots: true,
  headShape: 'bean',
  headTilt: 0.04,
  bodyShape: 'bean',
};

// French Army Captain Charles Barbier (1824 night-writing inventor)
export const CAPTAIN: CharSpec = {
  ...BASE,
  coat: '#1E3A5F',
  trousers: '#1B2536',
  accent: '#D97706',
  outfit: 'gent',
  hat: 'peaked',
  hatCol: '#17253B',
  walrus: true,
  hairCol: '#3B2F28',
  boots: true,
  headShape: 'squircle',
  headTilt: -0.03,
  bodyShape: 'barrel',
};

// Pompous Royal Institute School Director (banned Braille for 20 years)
export const DIRECTOR: CharSpec = {
  ...BASE,
  coat: '#4A1D24',
  trousers: '#1E1B1C',
  accent: '#C9963A',
  outfit: 'gent',
  hat: 'peaked',
  hatCol: '#24181A',
  walrus: true,
  hairCol: '#D1D5DB',
  boots: true,
  headShape: 'squircle',
  headTilt: -0.05,
  bodyShape: 'barrel',
};

// Fellow blind youth students at the Paris Institute (warm earth/sage tones)
export const CLASSMATE_A: CharSpec = {
  ...BASE,
  coat: '#B85C44',
  trousers: '#2E323A',
  accent: '#F0DFC8',
  outfit: 'sport',
  hairCol: '#2A1D16',
  boots: true,
  headShape: 'squircle',
  headTilt: -0.04,
  bodyShape: 'bean',
};

export const CLASSMATE_B: CharSpec = {
  ...BASE,
  coat: '#56785E',
  trousers: '#2A3038',
  accent: '#E2E6DA',
  outfit: 'sport',
  hairCol: '#5B3D24',
  boots: true,
  headShape: 'egg',
  headTilt: 0.03,
  bodyShape: 'bean',
};
