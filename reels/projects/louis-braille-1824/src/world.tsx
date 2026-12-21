// Four richly lit PBR 3D worlds for "Louis Braille (1824)" using the exact master-animated-shorts lightkit & tex2 system.
import React, { useMemo } from 'react';
import * as THREE from 'three';
import { V3, shotNo, setOf, HALL_X, TRENCH_X, DORM_X, OFFICE_X } from './cues';
import { Actor } from './cast';
import { ct } from './tex2';

export type FxLight = { pos: V3; col: string; i: number; rim?: number };

// Canvas chalkboard texture for 1824 Paris Institute (switches to 130+ Languages legacy in S11-S13!)
function makeBrailleBoardTex(legacy: boolean): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 1280;
  c.height = 640;
  const g = c.getContext('2d')!;
  const gr = g.createLinearGradient(0, 0, 1280, 640);
  gr.addColorStop(0, '#18362B');
  gr.addColorStop(0.5, '#1F4436');
  gr.addColorStop(1, '#142B22');
  g.fillStyle = gr;
  g.fillRect(0, 0, 1280, 640);

  if (!legacy) {
    g.fillStyle = 'rgba(255,255,255,0.92)';
    g.font = 'bold 42px Georgia, serif';
    g.fillText('ROYAL INSTITUTE FOR BLIND YOUTH — PARIS 1824', 90, 92);
    g.strokeStyle = 'rgba(255,255,255,0.35)';
    g.lineWidth = 3;
    g.beginPath(); g.moveTo(90, 114); g.lineTo(1190, 114); g.stroke();

    // Draw 12-dot military column vs 6-dot Braille grid in chalk!
    g.fillStyle = '#FCA5A5';
    g.font = 'bold 34px Georgia, serif';
    g.fillText('12 DOTS (ARMY)', 190, 188);
    for (let r = 0; r < 6; r++) {
      for (let col = 0; col < 2; col++) {
        g.beginPath();
        g.arc(285 + col * 58, 240 + r * 54, 14, 0, Math.PI * 2);
        g.fillStyle = '#F87171';
        g.fill();
      }
    }

    g.fillStyle = '#93C5FD';
    g.font = 'bold 36px Georgia, serif';
    g.fillText('6 DOTS (BRAILLE)', 760, 188);
    for (let r = 0; r < 3; r++) {
      for (let col = 0; col < 2; col++) {
        g.beginPath();
        g.arc(870 + col * 72, 265 + r * 72, 20, 0, Math.PI * 2);
        g.fillStyle = '#60A5FA';
        g.fill();
      }
    }
    g.strokeStyle = '#93C5FD';
    g.lineWidth = 5;
    g.strokeRect(820, 218, 172, 240);
  } else {
    g.fillStyle = '#FEF08A';
    g.font = 'bold 64px Georgia, serif';
    g.textAlign = 'center';
    g.fillText('BRAILLE — 130+ LANGUAGES', 640, 150);
    g.fillStyle = '#FFFFFF';
    g.font = 'bold 38px Georgia, serif';
    g.fillText('OFFICIAL WORLDWIDE · UNESCO WORLD BRAILLE DAY', 640, 220);
    // Row of glowing 6-dot cells for A, B, C, ♪
    const cells = [
      { l: 'A', d: [1, 0, 0, 0, 0, 0] },
      { l: 'B', d: [1, 0, 1, 0, 0, 0] },
      { l: 'C', d: [1, 1, 0, 0, 0, 0] },
      { l: '3', d: [1, 1, 0, 0, 0, 0] },
      { l: '♪', d: [1, 1, 0, 1, 0, 1] },
    ];
    cells.forEach((cell, ci) => {
      const cx = 240 + ci * 200;
      for (let r = 0; r < 3; r++) {
        for (let col = 0; col < 2; col++) {
          const on = cell.d[r * 2 + col] === 1;
          g.beginPath();
          g.arc(cx - 24 + col * 48, 320 + r * 52, on ? 16 : 8, 0, Math.PI * 2);
          g.fillStyle = on ? '#60A5FA' : 'rgba(255,255,255,0.28)';
          g.fill();
        }
      }
      g.fillStyle = '#FFFFFF';
      g.font = 'bold 48px Georgia, serif';
      g.fillText(cell.l, cx, 535);
    });
  }
  const tx = new THREE.CanvasTexture(c);
  tx.colorSpace = THREE.SRGBColorSpace;
  return tx;
}

// Red "BANNED 20 YEARS" poster/sign texture for Director's Office!
function makeBannedTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 320;
  const g = c.getContext('2d')!;
  g.fillStyle = '#F5EDE0';
  g.fillRect(0, 0, 512, 320);
  // 6 dots beneath stamp
  for (let r = 0; r < 3; r++) {
    for (let col = 0; col < 2; col++) {
      g.beginPath();
      g.arc(220 + col * 72, 90 + r * 70, 16, 0, Math.PI * 2);
      g.fillStyle = '#94A3B8';
      g.fill();
    }
  }
  g.save();
  g.translate(256, 160);
  g.rotate(-0.14);
  g.strokeStyle = '#DC2626';
  g.lineWidth = 14;
  g.strokeRect(-210, -76, 420, 152);
  g.fillStyle = 'rgba(220,38,38,0.14)';
  g.fillRect(-210, -76, 420, 152);
  g.fillStyle = '#DC2626';
  g.font = '900 72px sans-serif';
  g.textAlign = 'center';
  g.fillText('BANNED', 0, 14);
  g.font = '900 30px sans-serif';
  g.fillText('20 YEARS', 0, 56);
  g.restore();
  const tx = new THREE.CanvasTexture(c);
  tx.colorSpace = THREE.SRGBColorSpace;
  return tx;
}

// Green/Gold "UNBANNED — 1854 · FRANCE" official decree texture for Shot 12!
function makeUnbannedTex(): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 320;
  const g = c.getContext('2d')!;
  g.fillStyle = '#FFFBEB';
  g.fillRect(0, 0, 512, 320);
  // Subtle blue 6-dot grid beneath decree
  for (let r = 0; r < 3; r++) {
    for (let col = 0; col < 2; col++) {
      g.beginPath();
      g.arc(220 + col * 72, 90 + r * 70, 16, 0, Math.PI * 2);
      g.fillStyle = 'rgba(37, 99, 235, 0.25)';
      g.fill();
    }
  }
  g.save();
  g.translate(256, 160);
  g.rotate(-0.06);
  g.strokeStyle = '#15803D';
  g.lineWidth = 14;
  g.strokeRect(-218, -80, 436, 160);
  g.fillStyle = 'rgba(21,128,61,0.12)';
  g.fillRect(-218, -80, 436, 160);
  g.fillStyle = '#15803D';
  g.font = '900 62px sans-serif';
  g.textAlign = 'center';
  g.fillText('UNBANNED', 0, 10);
  g.fillStyle = '#B45309';
  g.font = '900 30px sans-serif';
  g.fillText('FRANCE · 1854', 0, 56);
  g.restore();
  const tx = new THREE.CanvasTexture(c);
  tx.colorSpace = THREE.SRGBColorSpace;
  return tx;
}

export function fxLights(t: number): FxLight[] {
  const n = shotNo(t);
  const s = setOf(n);
  if (s === 'trench') {
    const fl = 7.5 + Math.sin(t * 24) * 1.2;
    return [
      { pos: [TRENCH_X + 0.95, 1.48, 0.15], col: '#FF9A2E', i: fl, rim: 0.95 },
      { pos: [TRENCH_X - 2.2, 3.2, -1.5], col: '#60A5FA', i: 4.5, rim: 0.5 },
    ];
  }
  if (s === 'dorm') {
    return [
      { pos: [DORM_X + 1.05, 1.38, 0.15], col: '#FFAA3B', i: 8.0, rim: 0.9 },
      { pos: [DORM_X - 2.2, 2.8, -1.8], col: '#818CF8', i: 5.0, rim: 0.45 },
    ];
  }
  if (s === 'office') {
    return [
      { pos: [OFFICE_X + 1.15, 1.5, -0.2], col: '#4ADE80', i: 7.0, rim: 0.65 },
      { pos: [OFFICE_X - 2.0, 3.0, 1.0], col: '#FFE0A3', i: 11, rim: 0.65 },
    ];
  }
  return [
    { pos: [HALL_X - 3.6, 3.2, 0.4], col: '#FFE4B5', i: 15, rim: 0.7 },
    { pos: [HALL_X + 1.4, 3.6, 1.2], col: '#FFF3D6', i: 8, rim: 0.45 },
  ];
}

export const World: React.FC<{ t: number; cam: V3; actors: Actor[] }> = ({ t }) => {
  const wood = useMemo(() => ct('bwood', 512, 512, (g, r) => {
    g.fillStyle = '#8F603B'; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 8; i++) {
      g.fillStyle = i % 2 ? 'rgba(0,0,0,0.06)' : 'rgba(255,255,255,0.04)';
      g.fillRect(0, i * 64, 512, 64);
      g.strokeStyle = 'rgba(30,15,5,0.25)'; g.lineWidth = 2;
      g.beginPath(); g.moveTo(0, i * 64); g.lineTo(512, i * 64); g.stroke();
      g.strokeStyle = 'rgba(60,32,14,0.22)';
      for (let k = 0; k < 5; k++) { g.beginPath(); g.moveTo(0, i * 64 + 10 + k * 11); g.lineTo(512, i * 64 + 10 + k * 11 + (r() - 0.5) * 6); g.stroke(); }
    }
  }, { srgb: true, repeat: [4, 4] }), []);
  const darkWood = useMemo(() => ct('bdwood', 512, 512, (g) => {
    g.fillStyle = '#4D2F1C'; g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 8; i++) { g.fillStyle = i % 2 ? 'rgba(0,0,0,0.1)' : 'rgba(255,255,255,0.03)'; g.fillRect(0, i * 64, 512, 64); }
  }, { srgb: true, repeat: [3, 3] }), []);
  const plaster = useMemo(() => ct('bplaster', 256, 256, (g, r) => {
    g.fillStyle = '#E6DAC4'; g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 140; i++) { g.fillStyle = i % 2 ? 'rgba(0,0,0,0.035)' : 'rgba(255,255,255,0.04)'; g.beginPath(); g.arc(r() * 256, r() * 256, 12 + r() * 16, 0, Math.PI * 2); g.fill(); }
  }, { srgb: true, repeat: [3, 2] }), []);
  const mud = useMemo(() => ct('bmud', 256, 256, (g, r) => {
    g.fillStyle = '#382B23'; g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 200; i++) { g.fillStyle = i % 2 ? 'rgba(0,0,0,0.12)' : 'rgba(90,70,50,0.08)'; g.beginPath(); g.arc(r() * 256, r() * 256, 6 + r() * 14, 0, Math.PI * 2); g.fill(); }
  }, { srgb: true, repeat: [4, 4] }), []);
  const boardEarly = useMemo(() => makeBrailleBoardTex(false), []);
  const boardLegacy = useMemo(() => makeBrailleBoardTex(true), []);
  const bannedTex = useMemo(() => makeBannedTex(), []);
  const unbannedTex = useMemo(() => makeUnbannedTex(), []);
  const btnTex = useMemo(() => ['3', '2', '1'].map((lbl, idx) => {
    const c = document.createElement('canvas'); c.width = c.height = 128;
    const g = c.getContext('2d')!;
    g.fillStyle = '#0F172A'; g.fillRect(0, 0, 128, 128);
    g.fillStyle = idx === 1 ? '#60A5FA' : '#FEF08A';
    g.font = '900 74px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(lbl, 64, 68);
    const tx = new THREE.CanvasTexture(c); tx.colorSpace = THREE.SRGBColorSpace;
    return tx;
  }), []);

  const n = shotNo(t);
  const s = setOf(n);
  const isLegacy = n >= 15;

  return (
    <group>
      {/* ===================== SET 1: 1824 PARIS ROYAL INSTITUTE HALL ===================== */}
      {s === 'hall' && (
        <group position={[HALL_X, 0, 0]}>
          <mesh name="hallFloor" rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[16, 16]} />
            <meshStandardMaterial map={wood} roughness={0.46} />
          </mesh>
          <mesh position={[0, 3.2, -3.8]} receiveShadow>
            <boxGeometry args={[14, 6.4, 0.25]} />
            <meshStandardMaterial map={plaster} roughness={0.88} />
          </mesh>
          <mesh position={[0, 0.85, -3.66]} receiveShadow>
            <boxGeometry args={[14, 1.7, 0.08]} />
            <meshStandardMaterial map={darkWood} roughness={0.68} />
          </mesh>
          {/* Left sunlit window wall */}
          <mesh position={[-4.8, 3.2, 0]} rotation={[0, Math.PI / 2, 0]}>
            <boxGeometry args={[12, 6.4, 0.25]} />
            <meshStandardMaterial map={darkWood} roughness={0.72} />
          </mesh>
          <mesh position={[-4.64, 2.7, -0.6]} rotation={[0, Math.PI / 2, 0]}>
            <planeGeometry args={[2.6, 3.6]} />
            <meshBasicMaterial color="#FFF6DC" />
          </mesh>
          {/* Right wall */}
          <mesh position={[4.8, 3.2, 0]} rotation={[0, -Math.PI / 2, 0]}>
            <boxGeometry args={[12, 6.4, 0.25]} />
            <meshStandardMaterial map={plaster} roughness={0.88} />
          </mesh>
          {/* Chalkboard */}
          <group position={[0, 2.2, -3.58]}>
            <mesh castShadow>
              <boxGeometry args={[5.4, 2.65, 0.12]} />
              <meshStandardMaterial map={darkWood} roughness={0.6} />
            </mesh>
            <mesh position={[0, 0, 0.07]}>
              <planeGeometry args={[5.05, 2.32]} />
              <meshStandardMaterial map={isLegacy ? boardLegacy : boardEarly} roughness={0.78} />
            </mesh>
          </group>
          {/* Wooden student desks */}
          {[-1.55, 1.55].map((dx, i) => (
            <group key={i} position={[dx, 0, -1.1]}>
              <mesh position={[0, 0.78, 0]} castShadow receiveShadow>
                <boxGeometry args={[1.4, 0.08, 0.62]} />
                <meshStandardMaterial map={wood} roughness={0.55} />
              </mesh>
              <mesh position={[-0.6, 0.39, 0]}>
                <boxGeometry args={[0.09, 0.78, 0.5]} />
                <meshStandardMaterial color="#27272A" roughness={0.6} />
              </mesh>
              <mesh position={[0.6, 0.39, 0]}>
                <boxGeometry args={[0.09, 0.78, 0.5]} />
                <meshStandardMaterial color="#27272A" roughness={0.6} />
              </mesh>
            </group>
          ))}
          {/* Giant 20-pound embossed leather book on front desk in S01 & S02! */}
          {(n === 1 || n === 2) && (
            <group position={[0, 0, -0.22]}>
              <mesh position={[0, 0.78, 0]} castShadow receiveShadow>
                <boxGeometry args={[1.55, 0.09, 0.72]} />
                <meshStandardMaterial map={wood} roughness={0.52} />
              </mesh>
              <mesh position={[0, 0.99, 0]} rotation={[0, 0.08, 0]} castShadow>
                <boxGeometry args={[0.88, 0.34, 0.58]} />
                <meshStandardMaterial color="#6B341C" roughness={0.72} />
              </mesh>
              <mesh position={[0, 0.99, 0.28]} rotation={[0, 0.08, 0]}>
                <boxGeometry args={[0.82, 0.26, 0.05]} />
                <meshStandardMaterial color="#F3E8D2" roughness={0.9} />
              </mesh>
            </group>
          )}
          {/* Shot 11: Passing secret 6-dot note across classroom desks in total silence! */}
          {n === 11 && (
            <group position={[0, 0, -0.15]}>
              <mesh position={[0, 0.78, 0]} castShadow receiveShadow>
                <boxGeometry args={[2.15, 0.09, 0.78]} />
                <meshStandardMaterial map={wood} roughness={0.5} />
              </mesh>
              {/* Glowing 6-dot note smoothly sliding from Louis (left) to Classmate (right)! */}
              <group position={[-0.48 + Math.min(1, Math.max(0, (t - 48.8) / 2.2)) * 0.96, 0.85, 0.08]} rotation={[0, -0.08, 0]}>
                <mesh castShadow>
                  <boxGeometry args={[0.42, 0.02, 0.3]} />
                  <meshStandardMaterial color="#FAF6EE" roughness={0.8} />
                </mesh>
                {[0, 1, 2].map((r) =>
                  [0, 1].map((col) => (
                    <mesh key={`n-${r}-${col}`} position={[-0.05 + col * 0.1, 0.018, -0.07 + r * 0.07]}>
                      <sphereGeometry args={[0.022, 10, 10]} />
                      <meshStandardMaterial color="#2563EB" emissive="#3B82F6" emissiveIntensity={0.45} />
                    </mesh>
                  ))
                )}
              </group>
            </group>
          )}
          {/* Real 3D Elevator Button Panel with raised 6-dot Braille bumps in Shot 13! */}
          {n === 13 && (
            <group position={[0, 2.05, 0.35]}>
              {/* Brushed stainless-steel elevator panel */}
              <mesh castShadow>
                <boxGeometry args={[1.55, 2.15, 0.08]} />
                <meshStandardMaterial color="#94A3B8" metalness={0.78} roughness={0.28} />
              </mesh>
              <mesh position={[0, 0, 0.045]}>
                <boxGeometry args={[1.42, 2.02, 0.02]} />
                <meshStandardMaterial color="#CBD5E1" metalness={0.65} roughness={0.32} />
              </mesh>
              {/* 3 glowing round elevator floor buttons (left) + raised 3D 6-dot Braille bumps (right)! */}
              {[0.55, 0.0, -0.55].map((by, bi) => (
                <group key={bi} position={[0, by, 0.07]}>
                  {/* Illuminated circular elevator button with glowing floor number */}
                  <mesh position={[-0.32, 0, 0]} rotation={[Math.PI / 2, 0, 0]}>
                    <cylinderGeometry args={[0.17, 0.17, 0.05, 24]} />
                    <meshStandardMaterial color="#1E293B" metalness={0.5} roughness={0.3} />
                  </mesh>
                  <mesh position={[-0.32, 0, 0.028]}>
                    <ringGeometry args={[0.13, 0.16, 24]} />
                    <meshBasicMaterial color={bi === 1 ? '#60A5FA' : '#FEF08A'} />
                  </mesh>
                  <mesh position={[-0.32, 0, 0.03]}>
                    <circleGeometry args={[0.125, 24]} />
                    <meshBasicMaterial map={btnTex[bi]} />
                  </mesh>
                  {/* Raised 3D 6-dot Braille bumps directly beside each button! */}
                  {[0, 1, 2].map((r) =>
                    [0, 1].map((col) => {
                      const active = (bi === 0 && r === 0 && col === 0) ||
                        (bi === 1 && ((r === 0 && col === 0) || (r === 1 && col === 0))) ||
                        (bi === 2 && ((r === 0 && col === 0) || (r === 0 && col === 1)));
                      return (
                        <mesh key={`${r}-${col}`} position={[0.18 + col * 0.16, 0.12 - r * 0.12, active ? 0.03 : 0.01]}>
                          <sphereGeometry args={[active ? 0.045 : 0.02, 12, 12]} />
                          <meshStandardMaterial
                            color={active ? '#2563EB' : '#64748B'}
                            emissive={active ? '#3B82F6' : '#000000'}
                            emissiveIntensity={active ? 0.5 : 0}
                            roughness={0.25}
                          />
                        </mesh>
                      );
                    })
                  )}
                </group>
              ))}
            </group>
          )}
          {/* Shot 14: 3D Medicine Box with Red Cross + Raised Braille Bumps & Open Braille Book! */}
          {n === 14 && (
            <group position={[0, 0, -0.15]}>
              {/* Sunlit wooden tabletop */}
              <mesh position={[0, 0.78, 0]} castShadow receiveShadow>
                <boxGeometry args={[2.1, 0.09, 1.1]} />
                <meshStandardMaterial map={wood} roughness={0.48} />
              </mesh>
              {/* Left: Crisp white 3D Medicine Box with bold red cross + embossed 6-dot Braille bumps! */}
              <group position={[-0.44, 1.08, 0.06]} rotation={[0, 0.24, 0]}>
                <mesh castShadow receiveShadow>
                  <boxGeometry args={[0.62, 0.48, 0.34]} />
                  <meshStandardMaterial color="#F8FAFC" roughness={0.42} />
                </mesh>
                {/* Red medical cross on front face */}
                <mesh position={[-0.14, 0.04, 0.175]}>
                  <boxGeometry args={[0.16, 0.055, 0.01]} />
                  <meshStandardMaterial color="#DC2626" roughness={0.4} />
                </mesh>
                <mesh position={[-0.14, 0.04, 0.175]}>
                  <boxGeometry args={[0.055, 0.16, 0.01]} />
                  <meshStandardMaterial color="#DC2626" roughness={0.4} />
                </mesh>
                {/* Raised 3D 6-dot Braille bumps on medicine box! */}
                {[0, 1, 2].map((r) =>
                  [0, 1].map((col) => (
                    <mesh key={`med-${r}-${col}`} position={[0.08 + col * 0.08, 0.1 - r * 0.08, 0.176]}>
                      <sphereGeometry args={[0.024, 10, 10]} />
                      <meshStandardMaterial color="#2563EB" emissive="#3B82F6" emissiveIntensity={0.4} />
                    </mesh>
                  ))
                )}
              </group>
              {/* Right: Open 3D Braille Book with raised dot rows! */}
              <group position={[0.38, 0.88, 0.05]} rotation={[0, -0.18, 0]}>
                {/* Left & right open pages */}
                <mesh position={[-0.22, 0.04, 0]} rotation={[0, 0, 0.06]} castShadow>
                  <boxGeometry args={[0.42, 0.05, 0.56]} />
                  <meshStandardMaterial color="#FAF6EE" roughness={0.82} />
                </mesh>
                <mesh position={[0.22, 0.04, 0]} rotation={[0, 0, -0.06]} castShadow>
                  <boxGeometry args={[0.42, 0.05, 0.56]} />
                  <meshStandardMaterial color="#FAF6EE" roughness={0.82} />
                </mesh>
                {/* Raised Braille dot rows across the open page */}
                {[0, 1, 2, 3].map((row) =>
                  [0, 1, 2, 3].map((c) => (
                    <mesh key={`bk-${row}-${c}`} position={[0.08 + c * 0.085, 0.078, -0.16 + row * 0.1]}>
                      <sphereGeometry args={[0.018, 8, 8]} />
                      <meshStandardMaterial color="#2563EB" emissive="#3B82F6" emissiveIntensity={0.35} />
                    </mesh>
                  ))
                )}
              </group>
            </group>
          )}
          {/* Hanging warm brass pendant lamp */}
          <group position={[0, 4.5, -1.2]}>
            <mesh position={[0, 0.45, 0]}>
              <cylinderGeometry args={[0.025, 0.025, 0.9, 8]} />
              <meshStandardMaterial color="#C99A3B" metalness={0.7} roughness={0.3} />
            </mesh>
            <mesh>
              <sphereGeometry args={[0.2, 16, 12]} />
              <meshBasicMaterial color="#FFF7DB" />
            </mesh>
          </group>
        </group>
      )}

      {/* ===================== SET 2: 1824 MILITARY TRENCH AT NIGHT ===================== */}
      {s === 'trench' && (
        <group position={[TRENCH_X, 0, 0]}>
          <mesh name="trenchFloor" rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[14, 14]} />
            <meshStandardMaterial map={mud} roughness={0.92} />
          </mesh>
          {/* Wooden duckboards */}
          {Array.from({ length: 10 }).map((_, i) => (
            <mesh key={i} position={[0, 0.03, -2.5 + i * 0.55]} receiveShadow>
              <boxGeometry args={[2.2, 0.05, 0.36]} />
              <meshStandardMaterial map={darkWood} roughness={0.85} />
            </mesh>
          ))}
          {/* Back mud & timber trench wall */}
          <mesh position={[0, 1.4, -2.1]} receiveShadow>
            <boxGeometry args={[10, 2.8, 0.8]} />
            <meshStandardMaterial map={mud} roughness={0.95} />
          </mesh>
          {[-2.4, -1.2, 0, 1.2, 2.4].map((px, i) => (
            <mesh key={i} position={[px, 1.5, -1.68]} castShadow>
              <cylinderGeometry args={[0.11, 0.13, 3.0, 10]} />
              <meshStandardMaterial map={darkWood} roughness={0.88} />
            </mesh>
          ))}
          {/* Sandbags along trench parapet */}
          {[-1.6, -0.8, 0, 0.8, 1.6].map((sx, i) => (
            <mesh key={i} position={[sx, 2.85, -1.8]} rotation={[0, 0.08 * (i % 2 ? 1 : -1), 0]}>
              <boxGeometry args={[0.72, 0.28, 0.42]} />
              <meshStandardMaterial color="#6B5F4D" roughness={0.95} />
            </mesh>
          ))}
          {/* Glowing matchstick flame orb in Captain's hand! */}
          <mesh position={[0.52, 1.44, -0.18]}>
            <sphereGeometry args={[0.11, 14, 14]} />
            <meshBasicMaterial color="#FFF3B0" />
          </mesh>
          {/* Starry night sky dots */}
          {Array.from({ length: 24 }).map((_, i) => (
            <mesh key={i} position={[((i * 1.9) % 8) - 4, 3.6 + (i % 4) * 0.65, -4.5]}>
              <sphereGeometry args={[0.03, 6, 6]} />
              <meshBasicMaterial color="#E0E7FF" />
            </mesh>
          ))}
        </group>
      )}

      {/* ===================== SET 3: MIDNIGHT DORM & SECRET BLANKET TENT ===================== */}
      {s === 'dorm' && (
        <group position={[DORM_X, 0, 0]}>
          <mesh name="dormFloor" rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[14, 14]} />
            <meshStandardMaterial map={darkWood} roughness={0.55} />
          </mesh>
          <mesh position={[0, 3.0, -3.0]} receiveShadow>
            <boxGeometry args={[12, 6.0, 0.25]} />
            <meshStandardMaterial color="#1A1D36" roughness={0.88} />
          </mesh>
          {/* Moonlit dorm window */}
          <group position={[-1.85, 2.5, -2.84]}>
            <mesh>
              <planeGeometry args={[1.55, 2.3]} />
              <meshBasicMaterial color="#0C1328" />
            </mesh>
            <mesh position={[0.3, 0.55, 0.02]}>
              <circleGeometry args={[0.22, 24]} />
              <meshBasicMaterial color="#FEF3C7" />
            </mesh>
          </group>
          {/* Study desk / bed surface with warm amber candle + poking brass stylus + 6-dot note */}
          <group position={[0, 0, -0.45]}>
            <mesh position={[0, 0.84, 0]} castShadow receiveShadow>
              <boxGeometry args={[2.6, 0.1, 0.95]} />
              <meshStandardMaterial map={darkWood} roughness={0.55} />
            </mesh>
            {/* Glowing candle/lantern */}
            <group position={[n === 10 ? 0.0 : 0.72, 0.9, 0.1]}>
              <mesh position={[0, 0.12, 0]}>
                <cylinderGeometry args={[0.06, 0.08, 0.24, 12]} />
                <meshStandardMaterial color="#F5EBDC" roughness={0.7} />
              </mesh>
              <mesh position={[0, 0.3, 0]}>
                <sphereGeometry args={[0.09, 14, 14]} />
                <meshBasicMaterial color="#FFF4C2" />
              </mesh>
            </group>
            {/* 6-dot tactile parchment note + animated poking brass stylus! */}
            <mesh position={[-0.22, 0.91, 0.16]} rotation={[-Math.PI / 2, 0, 0.05]}>
              <planeGeometry args={[0.62, 0.44]} />
              <meshStandardMaterial color="#FAF6EE" roughness={0.85} />
            </mesh>
            {n === 10 && (
              <mesh position={[-0.22, 1.08 + Math.abs(Math.sin(t * 9)) * 0.08, 0.16]} rotation={[0.2, 0, -0.35]}>
                <cylinderGeometry args={[0.015, 0.028, 0.36, 10]} />
                <meshStandardMaterial color="#D97706" metalness={0.75} roughness={0.25} />
              </mesh>
            )}
          </group>
          {/* REAL DRAPED 3D QUILTED BLANKET TENT OVER STUDENTS IN SHOT 10! */}
          {n === 10 && (
            <group position={[0, 0, -0.5]}>
              {/* Left sloped blanket roof draping right down over Louis */}
              <mesh position={[-0.85, 1.85, 0.2]} rotation={[0, 0, 0.58]} castShadow>
                <boxGeometry args={[2.1, 0.14, 2.4]} />
                <meshStandardMaterial color="#312E81" roughness={0.92} />
              </mesh>
              {/* Right sloped blanket roof draping right down over Classmate */}
              <mesh position={[0.85, 1.85, 0.2]} rotation={[0, 0, -0.58]} castShadow>
                <boxGeometry args={[2.1, 0.14, 2.4]} />
                <meshStandardMaterial color="#312E81" roughness={0.92} />
              </mesh>
              {/* Cozy blanket inner back curtain closing the tent */}
              <mesh position={[0, 1.5, -1.05]}>
                <boxGeometry args={[3.4, 2.6, 0.12]} />
                <meshStandardMaterial color="#1E1B4B" roughness={0.95} />
              </mesh>
              {/* Soft white dorm pillow behind them */}
              <mesh position={[-0.45, 0.96, -0.82]} rotation={[0.25, 0.2, 0]}>
                <boxGeometry args={[0.75, 0.24, 0.42]} />
                <meshStandardMaterial color="#E2E8F0" roughness={0.9} />
              </mesh>
            </group>
          )}
        </group>
      )}

      {/* ===================== SET 4: SCHOOL DIRECTOR'S MAHOGANY OFFICE ===================== */}
      {s === 'office' && (
        <group position={[OFFICE_X, 0, 0]}>
          <mesh name="officeFloor" rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
            <planeGeometry args={[14, 14]} />
            <meshStandardMaterial map={darkWood} roughness={0.48} />
          </mesh>
          <mesh position={[0, 3.1, -3.0]} receiveShadow>
            <boxGeometry args={[12, 6.2, 0.25]} />
            <meshStandardMaterial color="#3B1E1A" roughness={0.78} />
          </mesh>
          {/* Giant framed BANNED 20 YEARS (S09) or UNBANNED FRANCE 1854 (S12) notice! */}
          {(t >= 43.05 || n === 12) && (
            <mesh position={[0, 2.45, -2.75]}>
              <planeGeometry args={[2.3, 1.45]} />
              <meshStandardMaterial map={n === 12 ? unbannedTex : bannedTex} roughness={0.7} />
            </mesh>
          )}
          {/* Heavy mahogany desk + green banker's lamp */}
          <group position={[0, 0, -0.45]}>
            <mesh position={[0, 0.86, 0]} castShadow receiveShadow>
              <boxGeometry args={[3.0, 0.12, 1.05]} />
              <meshStandardMaterial color="#4A2517" roughness={0.48} />
            </mesh>
            <group position={[0.95, 0.92, 0.08]}>
              <mesh position={[0, 0.24, 0]}>
                <cylinderGeometry args={[0.028, 0.028, 0.44, 10]} />
                <meshStandardMaterial color="#C99A3B" metalness={0.7} roughness={0.28} />
              </mesh>
              <mesh position={[0, 0.46, 0]} rotation={[0, 0, Math.PI / 2]}>
                <cylinderGeometry args={[0.12, 0.12, 0.42, 14, 1, false, 0, Math.PI]} />
                <meshStandardMaterial color="#15803D" emissive="#22C55E" emissiveIntensity={0.75} roughness={0.25} />
              </mesh>
            </group>
          </group>
        </group>
      )}
    </group>
  );
};
