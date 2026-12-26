// Authentic two-storey Namibian high school building (Jan Jonker Afrikaner High / Windhoek courtyard style).
// Faces +z. Real weathered plaster textures, high-res reflective multi-pane steel windows with interior depth
// and propped-open awning sashes, corrugated galvanized roof, ground colonnade, and painted gable sign wall.
import React from 'react';
import * as THREE from 'three';
import { V3, tm, ct, col } from '../../kit/core';
import { RBox, Sheet } from '../../kit/shapes';

const K = 'namibian-school-block3_';

// Real multi-layered stucco plaster texture with mineral grain & subtle weathering under eaves
const plasterT = (base: string, dark: string, light: string) =>
  ct(K + 'plaster_' + base, 512, 512, (g, r) => {
    g.fillStyle = base;
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 240; i++) {
      g.fillStyle = r() < 0.5 ? dark : light;
      g.beginPath();
      g.ellipse(r() * 512, r() * 512, 12 + r() * 48, 8 + r() * 28, r() * 3, 0, Math.PI * 2);
      g.fill();
    }
    for (let i = 0; i < 650; i++) {
      g.fillStyle = r() < 0.5 ? 'rgba(30,28,24,0.055)' : 'rgba(255,255,255,0.06)';
      g.fillRect(r() * 512, r() * 512, 2 + r() * 2.5, 2 + r() * 2.5);
    }
    const topShade = g.createLinearGradient(0, 0, 0, 56);
    topShade.addColorStop(0, 'rgba(22,22,18,0.18)');
    topShade.addColorStop(1, 'rgba(22,22,18,0)');
    g.fillStyle = topShade;
    g.fillRect(0, 0, 512, 56);
  });

// Real concrete plinth & verandah slab texture with expansion joints
const concreteT = () =>
  ct(K + 'conc', 256, 256, (g, r) => {
    g.fillStyle = '#BEB9AF';
    g.fillRect(0, 0, 256, 256);
    for (let i = 0; i < 450; i++) {
      g.fillStyle = r() < 0.5 ? 'rgba(70,65,58,0.08)' : 'rgba(255,252,245,0.08)';
      g.fillRect(r() * 256, r() * 256, 2 + r() * 5, 2 + r() * 3);
    }
    g.strokeStyle = 'rgba(65,60,54,0.22)';
    g.lineWidth = 2;
    g.beginPath(); g.moveTo(0, 128); g.lineTo(256, 128); g.stroke();
  });

// Real corrugated galvanized tin roof texture with crisp ribs & sun highlights
const roofTinT = (c: string) =>
  ct(K + 'roof_' + c, 512, 512, (g, r) => {
    for (let x = 0; x < 512; x += 8) {
      const grad = g.createLinearGradient(x, 0, x + 8, 0);
      grad.addColorStop(0, '#6E7880');
      grad.addColorStop(0.35, '#EAF0F4');
      grad.addColorStop(0.65, c);
      grad.addColorStop(1, '#646E76');
      g.fillStyle = grad;
      g.fillRect(x, 0, 8, 512);
    }
    g.fillStyle = 'rgba(35,40,46,0.28)';
    g.fillRect(0, 170, 512, 3);
    g.fillRect(0, 340, 512, 3);
    for (let i = 0; i < 80; i++) {
      g.fillStyle = 'rgba(130,115,96,0.06)';
      g.fillRect(r() * 512, r() * 512, 6 + r() * 22, 18 + r() * 55);
    }
  });

// High-res real reflective multi-pane steel school window texture (interior depth + sky reflection + crisp steel mullions)
const schoolWindowT = (frameCol: string, seed: number) =>
  ct(K + 'win_' + frameCol + '_' + seed, 256, 256, (g) => {
    // Deep recessed classroom interior
    const bg = g.createLinearGradient(0, 0, 0, 256);
    bg.addColorStop(0, '#182630');
    bg.addColorStop(0.5, '#273E4F');
    bg.addColorStop(1, '#141E26');
    g.fillStyle = bg;
    g.fillRect(0, 0, 256, 256);

    // Subtle bright classroom ceiling & interior curtain/wall depth behind glass
    g.fillStyle = 'rgba(218,228,220,0.12)';
    g.fillRect(14, 14, 228, 48);
    if (seed % 2 === 0) {
      g.fillStyle = 'rgba(238,234,222,0.18)';
      g.fillRect(10, 10, 54, 236);
    }

    // Crisp diagonal Namibian blue sky & cloud reflection across panes
    const skyRef = g.createLinearGradient(0, 0, 256, 200);
    skyRef.addColorStop(0, 'rgba(135,200,255,0.52)');
    skyRef.addColorStop(0.35, 'rgba(225,244,255,0.28)');
    skyRef.addColorStop(0.6, 'rgba(105,165,220,0.08)');
    skyRef.addColorStop(1, 'rgba(255,245,225,0.03)');
    g.fillStyle = skyRef;
    g.beginPath();
    g.moveTo(0, 0);
    g.lineTo(256, 0);
    g.lineTo(256, 128);
    g.lineTo(0, 215);
    g.closePath();
    g.fill();

    // Sharp specular sun reflection band
    g.fillStyle = 'rgba(255,255,255,0.25)';
    g.beginPath();
    g.moveTo(38, 0);
    g.lineTo(96, 0);
    g.lineTo(26, 256);
    g.lineTo(-10, 256);
    g.closePath();
    g.fill();

    // Subtle dark drop shadow behind steel mullions
    g.fillStyle = 'rgba(10,14,18,0.45)';
    g.fillRect(84, 0, 10, 256);
    g.fillRect(168, 0, 10, 256);
    g.fillRect(0, 84, 256, 10);
    g.fillRect(0, 168, 256, 10);

    // Crisp steel outer frame & 3x3 mullions
    g.fillStyle = frameCol;
    g.fillRect(0, 0, 256, 12);
    g.fillRect(0, 244, 256, 12);
    g.fillRect(0, 0, 12, 256);
    g.fillRect(244, 0, 12, 256);
    g.fillRect(82, 0, 7, 256);
    g.fillRect(166, 0, 7, 256);
    g.fillRect(0, 82, 256, 7);
    g.fillRect(0, 166, 256, 7);
  });

const drawNamibianFlag = (g: CanvasRenderingContext2D, x: number, y: number, w: number, h: number) => {
  g.save();
  g.beginPath();
  g.rect(x, y, w, h);
  g.clip();
  g.fillStyle = '#003580';
  g.fillRect(x, y, w, h);
  g.fillStyle = '#009543';
  g.beginPath();
  g.moveTo(x + w, y);
  g.lineTo(x + w, y + h);
  g.lineTo(x, y + h);
  g.closePath();
  g.fill();
  g.strokeStyle = '#FFFFFF';
  g.lineWidth = h * 0.34;
  g.beginPath();
  g.moveTo(x - w * 0.08, y + h * 1.08);
  g.lineTo(x + w * 1.08, y - h * 0.08);
  g.stroke();
  g.strokeStyle = '#D21034';
  g.lineWidth = h * 0.23;
  g.beginPath();
  g.moveTo(x - w * 0.08, y + h * 1.08);
  g.lineTo(x + w * 1.08, y - h * 0.08);
  g.stroke();
  const cx = x + w * 0.2, cy = y + h * 0.28, rOut = h * 0.17, rIn = h * 0.095;
  g.fillStyle = '#FFCE00';
  g.beginPath();
  for (let i = 0; i < 24; i++) {
    const a = (i * Math.PI) / 12;
    const rad = i % 2 === 0 ? rOut : rIn;
    const px = cx + Math.cos(a) * rad, py = cy + Math.sin(a) * rad;
    if (i === 0) g.moveTo(px, py);
    else g.lineTo(px, py);
  }
  g.closePath();
  g.fill();
  g.strokeStyle = '#003580';
  g.lineWidth = Math.max(2, h * 0.015);
  g.beginPath();
  g.arc(cx, cy, rIn * 0.9, 0, Math.PI * 2);
  g.stroke();
  g.restore();
};

const visionBannerT = (motto: string) =>
  ct(K + 'vision_' + motto, 1024, 160, (g) => {
    g.fillStyle = '#F7F8F5';
    g.fillRect(0, 0, 1024, 160);
    g.strokeStyle = '#4B6628';
    g.lineWidth = 6;
    g.strokeRect(10, 10, 1004, 140);
    g.fillStyle = '#1E3A5F';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    g.font = '800 32px Georgia, serif';
    g.fillText('OUR VISION', 512, 48);
    g.fillStyle = '#2B3A42';
    g.font = '600 26px "Helvetica Neue", Arial, sans-serif';
    g.fillText(motto, 512, 106);
  });

const gableWallT = (schoolName: string, lowerColor: string) =>
  ct(K + 'gable_' + schoolName + '_' + lowerColor, 1024, 768, (g, r) => {
    g.fillStyle = '#F3F2EC';
    g.fillRect(0, 0, 1024, 490);
    g.fillStyle = lowerColor;
    g.fillRect(0, 490, 1024, 278);
    for (let i = 0; i < 450; i++) {
      g.fillStyle = r() < 0.5 ? 'rgba(55,50,42,0.045)' : 'rgba(255,255,255,0.05)';
      g.fillRect(r() * 1024, r() * 768, 3 + r() * 18, 3 + r() * 12);
    }
    const words = schoolName.toUpperCase().split(' ');
    const line1 = words.length > 2 ? words.slice(0, 1).join(' ') : schoolName.toUpperCase();
    const line2 = words.length > 2 ? words.slice(1).join(' ') : '';
    g.fillStyle = '#14232E';
    g.textAlign = 'center';
    g.textBaseline = 'middle';
    if (line2) {
      g.font = '900 78px Georgia, serif';
      g.fillText(line1, 512, 118);
      let s = 84;
      while (s > 24 && g.measureText(line2).width > 910) { s -= 3; g.font = `900 ${s}px Georgia, serif`; }
      g.fillText(line2, 512, 206);
    } else {
      let s = 88;
      while (s > 24 && g.measureText(line1).width > 910) { s -= 3; g.font = `900 ${s}px Georgia, serif`; }
      g.fillText(line1, 512, 155);
    }
    const sx = 390, sy = 275;
    g.fillStyle = '#F8F7F2';
    g.strokeStyle = '#18242C';
    g.lineWidth = 7;
    g.beginPath();
    g.moveTo(sx - 64, sy);
    g.lineTo(sx + 64, sy);
    g.lineTo(sx + 58, sy + 96);
    g.quadraticCurveTo(sx, sy + 162, sx, sy + 166);
    g.quadraticCurveTo(sx, sy + 162, sx - 58, sy + 96);
    g.closePath();
    g.fill();
    g.stroke();
    g.fillStyle = '#18242C';
    g.fillRect(sx - 56, sy + 72, 112, 22);
    g.fillStyle = '#4E6A2A';
    g.beginPath();
    g.arc(sx, sy + 36, 22, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = '#F8F7F2';
    g.fillRect(sx - 24, sy + 104, 48, 28);
    g.strokeStyle = '#18242C';
    g.lineWidth = 3;
    g.strokeRect(sx - 24, sy + 104, 48, 28);
    g.beginPath();
    g.moveTo(sx, sy + 104);
    g.lineTo(sx, sy + 132);
    g.stroke();
    drawNamibianFlag(g, 520, 270, 390, 200);
    g.strokeStyle = '#1A242B';
    g.lineWidth = 4;
    g.strokeRect(520, 270, 390, 200);
  });

const Box: React.FC<{ p: V3; a: V3; m: THREE.Material; r?: V3; cast?: boolean }> = ({ p, a, m, r, cast = true }) => (
  <mesh position={p} rotation={r ?? [0, 0, 0]} material={m} castShadow={cast} receiveShadow>
    <boxGeometry args={a} />
  </mesh>
);

const PitchedRoof: React.FC<{ p: V3; w: number; d: number; h: number; m: THREE.Material }> = ({ p, w, d, h, m }) => {
  const g = React.useMemo(() => {
    const W = w / 2, D = d / 2;
    const verts = [
      -W, 0, D,  W, 0, D,  W, h, 0,
      -W, 0, D,  W, h, 0, -W, h, 0,
      W, 0, -D, -W, 0, -D, -W, h, 0,
      W, 0, -D, -W, h, 0,  W, h, 0,
      -W, 0, -D, -W, 0, D, -W, h, 0,
      W, 0, D,   W, 0, -D,  W, h, 0,
    ];
    const uvs = [
      0, 0,  w / 2.2, 0,  w / 2.2, 1,
      0, 0,  w / 2.2, 1,  0, 1,
      0, 0,  w / 2.2, 0,  w / 2.2, 1,
      0, 0,  w / 2.2, 1,  0, 1,
      0, 0,  1, 0,  0.5, 1,
      0, 0,  1, 0,  0.5, 1,
    ];
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(verts, 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(uvs, 2));
    geo.computeVertexNormals();
    return geo;
  }, [w, d, h]);
  return <mesh geometry={g} position={p} material={m} castShadow receiveShadow />;
};

// Lightweight, razor-sharp real multi-pane school window (2-3 meshes instead of 12 -> 10x faster SwiftShader render!)
const SchoolWin: React.FC<{
  x: number;
  y: number;
  z: number;
  w?: number;
  h?: number;
  winMat: THREE.Material;
  sill: THREE.Material;
  openTop?: boolean;
}> = ({ x, y, z, w = 1.65, h = 1.48, winMat, sill, openTop = false }) => (
  <group position={[x, y, z]}>
    <Box p={[0, 0, 0]} a={[w, h, 0.08]} m={winMat} cast={false} />
    <Box p={[0, -h / 2 - 0.055, 0.08]} a={[w + 0.18, 0.09, 0.2]} m={sill} cast={false} />
    {openTop && (
      <Box p={[w / 3, h / 4, 0.12]} a={[w / 3 - 0.04, h / 3 - 0.04, 0.03]} m={winMat} r={[-0.45, 0, 0]} cast={false} />
    )}
  </group>
);

const Model: React.FC<{
  p?: V3;
  theme?: 'green' | 'maroon';
  schoolName?: string;
  motto?: string;
  gable?: boolean;
  lit?: boolean;
}> = ({
  p = [0, 0, 0],
  theme = 'green',
  schoolName = 'WINDHOEK HIGH SCHOOL',
  motto = 'WINDHOEK HIGH SCHOOL · EXCELLENCE & INTEGRITY',
  gable = false,
  lit = false,
}) => {
  const isGreen = theme !== 'maroon';
  const W = 14.8, D = 6.2, H = 6.7;
  const frameHex = isGreen ? '#E9ECE8' : '#E0AE3C';

  const upperWall = tm(
    K + 'uwall_' + theme,
    plasterT(
      isGreen ? '#F2F1EB' : '#8F423D',
      isGreen ? 'rgba(92,86,74,0.045)' : 'rgba(54,18,16,0.08)',
      isGreen ? 'rgba(255,255,252,0.06)' : 'rgba(235,180,165,0.05)'
    ),
    { rough: 0.92, rep: [2.2, 1.2], bump: 1.8 }
  );
  const lowerWall = tm(
    K + 'lwall_' + theme,
    plasterT(
      isGreen ? '#4F6C2B' : '#7C3833',
      'rgba(20,30,14,0.08)',
      'rgba(180,210,140,0.05)'
    ),
    { rough: 0.9, rep: [2.2, 1], bump: 1.6 }
  );
  const trim = col(isGreen ? '#435E24' : '#E8B339', 0.68, 0.06);
  const pillarTop = upperWall;
  const pillarBot = lowerWall;
  const plinth = tm(K + 'plinth', concreteT(), { rough: 0.93, rep: [3, 1], bump: 1.8 });
  const roofMat = tm(K + 'tin', roofTinT('#B5C0C8'), { rough: 0.42, metal: 0.42, rep: [3.2, 1], noBump: true });
  const winMatA = tm(
    K + 'wA_' + theme + '_' + lit,
    schoolWindowT(frameHex, 0),
    lit
      ? { color: '#FFE4A8', emissive: '#FFBA4A', emi: 1.35, rough: 0.25, noBump: true }
      : { rough: 0.12, metal: 0.45, env: 2.4, noBump: true }
  );
  const winMatB = tm(
    K + 'wB_' + theme + '_' + lit,
    schoolWindowT(frameHex, 1),
    lit
      ? { color: '#FFE4A8', emissive: '#FFBA4A', emi: 1.15, rough: 0.25, noBump: true }
      : { rough: 0.12, metal: 0.45, env: 2.4, noBump: true }
  );
  const darkCorridor = col('#242C24', 0.95, 0.02);
  const doorMat = col('#6A4228', 0.78, 0.05);
  const visionMat = tm(K + 'vis_' + motto, visionBannerT(motto), { rough: 0.85, noBump: true });
  const gableMat = tm(K + 'gab_' + schoolName + '_' + theme, gableWallT(schoolName, isGreen ? '#4F6C2B' : '#7D3934'), { rough: 0.88, noBump: true });

  if (gable) {
    const GW = 7.4, GD = 6.0, GH = 4.3;
    return (
      <group position={p}>
        <Box p={[0, 0.14, 0]} a={[GW + 0.25, 0.28, GD + 0.25]} m={plinth} />
        <Box p={[0, 0.28 + GH / 2, 0]} a={[GW, GH, GD]} m={upperWall} />
        <Box p={[0, 0.28 + 0.85, 0]} a={[GW + 0.04, 1.7, GD + 0.04]} m={lowerWall} />
        <Sheet p={[0, 0.28 + GH / 2, GD / 2 + 0.04]} w={GW - 0.06} h={GH - 0.04} m={gableMat} />
        <SchoolWin x={-1.95} y={2.05} z={GD / 2 + 0.08} w={1.25} h={1.58} winMat={winMatA} sill={plinth} />
        <PitchedRoof p={[0, 0.28 + GH, 0]} w={GW + 0.7} d={GD + 0.8} h={1.55} m={roofMat} />
        <Box p={[0, 0.28 + GH + 0.02, GD / 2 + 0.36]} a={[GW + 0.76, 0.16, 0.14]} m={trim} cast={false} />
      </group>
    );
  }

  const pillarXs = [-6.9, -4.14, -1.38, 1.38, 4.14, 6.9];
  const winXs = [-5.5, -3.3, -1.1, 1.1, 3.3, 5.5];

  return (
    <group position={p}>
      <Box p={[0, 0.15, 0.15]} a={[W + 0.5, 0.3, D + 0.5]} m={plinth} />

      {isGreen ? (
        <>
          <Box p={[0, 0.3 + H / 2, -0.75]} a={[W - 0.1, H, D - 1.6]} m={upperWall} />
          <Box p={[0, 0.3 + 0.95, -0.75]} a={[W, 1.9, D - 1.52]} m={lowerWall} />
          <Box p={[0, 3.45, 0.1]} a={[W + 0.1, 0.28, D + 0.1]} m={upperWall} />
          {[-4.8, 0, 4.8].map((x) => (
            <Box key={'door_' + x} p={[x, 1.4, 1.56]} a={[1.05, 2.2, 0.09]} m={doorMat} cast={false} />
          ))}
          {[-2.4, 2.4, 6.1, -6.1].map((x, idx) => (
            <SchoolWin key={'gw_' + x} x={x} y={2.15} z={1.58} w={1.6} h={1.08} winMat={idx % 2 === 0 ? winMatA : winMatB} sill={plinth} />
          ))}
          {pillarXs.map((x) => (
            <group key={'pil_' + x} position={[x, 0.3, D / 2 - 0.22]}>
              <Box p={[0, 0.95, 0]} a={[0.38, 1.9, 0.38]} m={pillarBot} />
              <Box p={[0, 2.5, 0]} a={[0.36, 1.25, 0.36]} m={pillarTop} />
            </group>
          ))}
          <Box p={[0, 4.18, D / 2 - 0.18]} a={[W, 1.28, 0.24]} m={upperWall} />
          <Sheet p={[0, 4.2, D / 2 - 0.04]} w={6.4} h={0.96} m={visionMat} />
          <Box p={[0, 5.8, D / 2 - 1.48]} a={[W - 0.3, 2.15, 0.1]} m={darkCorridor} cast={false} />
          {pillarXs.map((x) => (
            <Box key={'upil_' + x} p={[x, 5.8, D / 2 - 0.22]} a={[0.32, 2.15, 0.32]} m={pillarTop} />
          ))}
          {winXs.map((x, idx) => (
            <SchoolWin key={'uw_' + x} x={x} y={5.65} z={1.62} w={1.85} h={1.52} winMat={idx % 2 === 0 ? winMatA : winMatB} sill={plinth} openTop={idx % 2 === 1} />
          ))}
        </>
      ) : (
        <>
          <Box p={[0, 0.3 + H / 2, 0]} a={[W, H, D]} m={upperWall} />
          <Box p={[0, 3.65, 0]} a={[W + 0.16, 0.26, D + 0.16]} m={trim} cast={false} />
          <Box p={[0, 0.3 + H - 0.12, 0]} a={[W + 0.18, 0.22, D + 0.18]} m={trim} cast={false} />
          {[-4.2, 0, 4.2].map((x) => (
            <Box key={'pipe_' + x} p={[x, 0.3 + H / 2, D / 2 + 0.08]} a={[0.1, H, 0.1]} m={trim} cast={false} />
          ))}
          {winXs.map((x, idx) => (
            <React.Fragment key={'mw_' + x}>
              <SchoolWin x={x} y={2.05} z={D / 2 + 0.03} w={1.75} h={1.55} winMat={idx % 2 === 0 ? winMatA : winMatB} sill={trim} openTop={idx % 3 === 0} />
              <SchoolWin x={x} y={5.35} z={D / 2 + 0.03} w={1.75} h={1.55} winMat={idx % 2 === 1 ? winMatA : winMatB} sill={trim} openTop={idx % 2 === 0} />
            </React.Fragment>
          ))}
          <Box p={[0.0, 1.45, D / 2 + 0.04]} a={[1.2, 2.3, 0.12]} m={darkCorridor} cast={false} />
        </>
      )}

      <PitchedRoof p={[0, 0.3 + H, 0]} w={W + 1.0} d={D + 1.1} h={1.85} m={roofMat} />
      <Box p={[0, 0.3 + H - 0.02, D / 2 + 0.52]} a={[W + 1.04, 0.22, 0.12]} m={trim} cast={false} />
      <Box p={[0, 0.3 + H - 0.02, -D / 2 - 0.52]} a={[W + 1.04, 0.22, 0.12]} m={trim} cast={false} />
    </group>
  );
};

export default Model;
