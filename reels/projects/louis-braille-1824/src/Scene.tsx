// LOCKED LIGHT via lightkit.tsx (LIGHT.md) + draw.ts + lookmotion.ts — exact master-animated-shorts 3D engine!
import React from 'react';
import * as THREE from 'three';
import { useThree } from '@react-three/fiber';
import { V3, camAt, palette, sunDir, clamp, shotNo, setOf, HALL_X, TRENCH_X, DORM_X, OFFICE_X } from './cues';
import { Actor, castAt } from './cast';
import { castLook } from './lookmotion';
import { charTexture, setFrame, setLook, CW, CH, PX, OY as CANVAS_OY, FEET } from './draw';
import { World, fxLights } from './world';
import { setRimLights, lightSide } from './rimcard';
import { LitCard, LightPost, setCardLights, CardLight } from './lightkit';

const sunTarget = new THREE.Object3D();

const Setup: React.FC<{ t: number }> = ({ t }) => {
  const { gl, camera } = useThree();
  const pal = palette(t);
  gl.toneMapping = THREE.ACESFilmicToneMapping;
  gl.toneMappingExposure = pal.exp;
  gl.shadowMap.enabled = true;
  gl.shadowMap.type = THREE.PCFShadowMap;
  const c = camAt(t);
  const cam = camera as THREE.PerspectiveCamera;
  cam.position.set(...c.p);
  cam.up.set(0, 1, 0);
  cam.lookAt(...c.l);
  cam.rotateZ(c.r);
  cam.near = c.near;
  cam.far = 600;
  cam.fov = c.f;
  cam.updateProjectionMatrix();
  return null;
};

let BLOB: THREE.Texture | null = null;
const blobTex = () => {
  if (BLOB) return BLOB;
  const c = document.createElement('canvas');
  c.width = c.height = 128;
  const g = c.getContext('2d')!;
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(0,0,0,0.85)');
  gr.addColorStop(0.45, 'rgba(0,0,0,0.48)');
  gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr;
  g.fillRect(0, 0, 128, 128);
  BLOB = new THREE.CanvasTexture(c);
  return BLOB;
};

const Contact: React.FC<{ a: Actor }> = ({ a }) => {
  const s = a.s ?? 1;
  return (
    <mesh position={[a.pos[0], a.pos[1] + 0.014, a.pos[2]]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={2}>
      <planeGeometry args={[0.64 * s, 0.36 * s]} />
      <meshBasicMaterial map={blobTex()} color="#1A0E38" transparent opacity={0.62} depthWrite={false} />
    </mesh>
  );
};

const Char: React.FC<{ a: Actor; cam: V3 }> = ({ a, cam }) => {
  const s = a.s ?? 1;
  const side = lightSide(a.pos, cam, 1.4 * s);
  const tex = charTexture(side ? { ...a.spec, shadeSide: (side > 0 ? -1 : 1) as 1 | -1 } : a.spec);
  const w = (CW / PX) * s;
  const h = (CH / PX) * s;
  const feet = ((CH - (CANVAS_OY + FEET)) / PX) * s;
  const pitch = Math.atan2(cam[1] - (a.pos[1] + 0.9), Math.hypot(cam[0] - a.pos[0], cam[2] - a.pos[2]));
  const tilt = clamp((pitch - 0.25) * 0.5, 0, 0.06);
  return (
    <LitCard
      id={a.id}
      tex={tex}
      base={a.pos}
      w={w}
      h={h}
      yOff={-feet}
      pivot={a.pivot ?? 1.0 * s}
      roll={a.roll ?? 0}
      cam={cam}
      shadow={!a.noShadow}
      texPx={[CW, CH]}
      tilt={tilt}
    />
  );
};

export const Scene: React.FC<{ t: number; frame: number }> = ({ t, frame }) => {
  setFrame(frame);
  setLook('locked', false);
  const pal = palette(t);
  const c = camAt(t);
  const n = shotNo(t);
  const s = setOf(n);
  const roomX = s === 'trench' ? TRENCH_X : s === 'dorm' ? DORM_X : s === 'office' ? OFFICE_X : HALL_X;
  const floorName = s === 'trench' ? 'trenchFloor' : s === 'dorm' ? 'dormFloor' : s === 'office' ? 'officeFloor' : 'hallFloor';

  const sd = sunDir(t);
  const sDist = 34;
  const sc = 8;
  const actors = castLook(t, c.p);
  const pts = fxLights(t).slice(0, 3);
  const isNight = s === 'trench' || s === 'dorm';

  const card: CardLight[] = [
    { dir: sd, col: pal.sun, cardCol: '#FFF4E2', i: pal.sunI * 0.85, rim: isNight ? 0.5 : 0 },
    ...pts.map((l) => ({ pos: l.pos, col: l.col, cardCol: isNight ? '#FFEDD2' : '#FFF8EC', i: l.i, rim: l.rim ?? 1.2 })),
  ];
  const lead = actors[0];
  const level = isNight ? 1.48 / pal.exp : 1.30 / pal.exp;
  setCardLights(card, { amb: pal.amb, ambI: pal.ambI, at: lead?.pos ?? c.l, level });
  setRimLights([
    { dir: sd, col: pal.sun, s: pal.sunI * 0.14, shadow: false },
    ...pts.map((l, i) => ({ pos: l.pos, col: l.col, s: l.i * 0.35, shadow: i === 0 })),
  ]);

  return (
    <>
      <Setup t={t} />
      <color attach="background" args={[pal.fog]} />
      <fog attach="fog" args={[pal.fog, pal.fogNear, pal.fogFar]} />
      <hemisphereLight args={[pal.hemiTop, pal.hemiBot, pal.hemi]} />
      <primitive object={sunTarget} position={[roomX, 1.0, -1.0]} />
      <directionalLight
        target={sunTarget}
        position={[roomX + sd[0] * sDist, 1.0 + sd[1] * sDist, -1.0 + sd[2] * sDist]}
        intensity={pal.sunI}
        color={pal.sun}
        castShadow
        shadow-mapSize-width={1024}
        shadow-mapSize-height={1024}
        shadow-normalBias={0.02}
        shadow-camera-left={-sc}
        shadow-camera-right={sc}
        shadow-camera-top={sc}
        shadow-camera-bottom={-sc}
        shadow-camera-near={5}
        shadow-camera-far={70}
        shadow-bias={-0.0005}
      />
      {pts.map((l, i) => (
        <pointLight key={'pl' + i} position={l.pos} intensity={l.i} color={l.col} decay={2} distance={0} castShadow={false} />
      ))}
      <World t={t} cam={c.p} actors={actors} />
      {actors.map((a) => (
        <Char key={a.id} a={a} cam={c.p} />
      ))}
      {actors.map((a) => (
        <Contact key={'c' + a.id} a={a} />
      ))}
      <LightPost
        fd={c.fd}
        ap={c.ap}
        bloom={pal.bloom}
        expo={pal.exp}
        probe={[roomX, 1.6, -1.5]}
        pkey={s}
        floors={[floorName]}
        refl={isNight ? 0.18 : 0.32}
        metal={1.25}
      />
    </>
  );
};
