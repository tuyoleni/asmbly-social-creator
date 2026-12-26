// Displaced Windhoek Khomas Hochland / Auas mountain horizon + instanced Namibian grass tufts
// Implements displacement terrain, procedural rock/bushveld shading, and single-draw-call InstancedMesh foliage.
import React from 'react';
import * as THREE from 'three';
import { V3, rnd } from '../../kit/core';

const Model: React.FC<{ p?: V3; ridge?: boolean; tufts?: boolean }> = ({
  p = [0, 0, 0],
  ridge = true,
  tufts = true,
}) => {
  // 1. Displaced mountain ridge geometry with rocky ochre / dry bushveld vertex colors
  const ridgeGeo = React.useMemo(() => {
    const W = 150, D = 38, segX = 72, segZ = 18;
    const geo = new THREE.PlaneGeometry(W, D, segX, segZ);
    geo.rotateX(-Math.PI / 2);
    const pos = geo.attributes.position;
    const colors: number[] = [];
    const cBase = new THREE.Color('#B58A5E');
    const cRock = new THREE.Color('#8D6648');
    const cBush = new THREE.Color('#6F7648');
    const cPeak = new THREE.Color('#C7A682');
    const tmp = new THREE.Color();

    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const z = pos.getZ(i);
      // Taper height to 0 at front & back edges so it sits seamlessly in the desert ground
      const zEnv = Math.max(0, Math.sin(((z + D / 2) / D) * Math.PI));
      const xEnv = Math.max(0.15, 1 - Math.pow(x / (W * 0.55), 4));
      // Multi-octave craggy Namibian koppie / Auas mountain displacement
      const h1 = Math.sin(x * 0.055 + 0.7) * 5.2 + Math.cos(x * 0.11 - 0.4) * 3.1;
      const h2 = Math.sin(x * 0.23 + z * 0.17) * 1.45 + Math.cos(x * 0.41 - z * 0.29) * 0.65;
      const h = Math.max(0, (7.4 + h1 + h2) * zEnv * xEnv);
      pos.setY(i, h);

      // Blend bushveld olive on low slopes -> terracotta rock -> sunlit ochre peak
      if (h < 2.2) tmp.copy(cBase).lerp(cBush, 0.42);
      else if (h < 7.5) tmp.copy(cBush).lerp(cRock, (h - 2.2) / 5.3);
      else tmp.copy(cRock).lerp(cPeak, Math.min(1, (h - 7.5) / 5.5));
      colors.push(tmp.r, tmp.g, tmp.b);
    }
    geo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
    geo.computeVertexNormals();
    return geo;
  }, []);

  const ridgeMat = React.useMemo(
    () => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.94, metalness: 0.02 }),
    []
  );

  // 2. Single-draw-call InstancedMesh dry Namibian grass tufts scattered along courtyard perimeter
  const tuftRef = React.useRef<THREE.InstancedMesh>(null);
  const tuftCount = 140;
  const tuftGeo = React.useMemo(() => {
    const g = new THREE.ConeGeometry(0.055, 0.34, 4);
    g.translate(0, 0.17, 0);
    return g;
  }, []);
  const tuftMat = React.useMemo(
    () => new THREE.MeshStandardMaterial({ color: '#7D8B44', roughness: 0.88, metalness: 0.0 }),
    []
  );

  React.useLayoutEffect(() => {
    const mesh = tuftRef.current;
    if (!mesh) return;
    const dummy = new THREE.Object3D();
    const color = new THREE.Color();
    for (let i = 0; i < tuftCount; i++) {
      // Cluster along left/right edges & back verge so center tarmac stays clean
      const side = i % 2 === 0 ? -1 : 1;
      const x = side * (4.6 + rnd(i * 11 + 1) * 14.0);
      const z = -2.5 - rnd(i * 17 + 3) * 16.0;
      const s = 0.65 + rnd(i * 23 + 5) * 0.9;
      dummy.position.set(x, 0, z);
      dummy.rotation.set((rnd(i * 7) - 0.5) * 0.35, rnd(i * 13) * Math.PI * 2, (rnd(i * 19) - 0.5) * 0.35);
      dummy.scale.set(s, s * (0.8 + rnd(i * 29) * 0.6), s);
      dummy.updateMatrix();
      mesh.setMatrixAt(i, dummy.matrix);
      // Warm golden-olive dry Namibian grass variation
      color.setHSL(0.18 + rnd(i * 31) * 0.07, 0.36 + rnd(i * 37) * 0.14, 0.34 + rnd(i * 41) * 0.14);
      mesh.setColorAt(i, color);
    }
    mesh.instanceMatrix.needsUpdate = true;
    if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  }, []);

  return (
    <group position={p}>
      {ridge && <mesh position={[0, -0.2, -38]} geometry={ridgeGeo} material={ridgeMat} receiveShadow />}
      {tufts && <instancedMesh ref={tuftRef} args={[tuftGeo, tuftMat, tuftCount]} receiveShadow />}
    </group>
  );
};

export default Model;
