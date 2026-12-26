// Tall galvanized steel Namibian school courtyard flagpole with rippling Namibian flag
import React from 'react';
import * as THREE from 'three';
import { V3, tm, ct, col } from '../../kit/core';
import { RBox, Post } from '../../kit/shapes';

const K = 'namibian-flagpole1_';

const flagT = () =>
  ct(K + 'flag', 512, 340, (g) => {
    const w = 512, h = 340;
    g.fillStyle = '#003580';
    g.fillRect(0, 0, w, h);
    g.fillStyle = '#009543';
    g.beginPath();
    g.moveTo(w, 0);
    g.lineTo(w, h);
    g.lineTo(0, h);
    g.closePath();
    g.fill();
    g.strokeStyle = '#FFFFFF';
    g.lineWidth = h * 0.34;
    g.beginPath();
    g.moveTo(-w * 0.08, h * 1.08);
    g.lineTo(w * 1.08, -h * 0.08);
    g.stroke();
    g.strokeStyle = '#D21034';
    g.lineWidth = h * 0.23;
    g.beginPath();
    g.moveTo(-w * 0.08, h * 1.08);
    g.lineTo(w * 1.08, -h * 0.08);
    g.stroke();
    const cx = w * 0.2, cy = h * 0.28, rOut = h * 0.17, rIn = h * 0.095;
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
    g.lineWidth = 4;
    g.beginPath();
    g.arc(cx, cy, rIn * 0.9, 0, Math.PI * 2);
    g.stroke();
  });

const Model: React.FC<{ p?: V3; height?: number; flag?: boolean }> = ({ p = [0, 0, 0], height = 7.2, flag = true }) => {
  const poleMat = col('#C5CDD4', 0.35, 0.72);
  const plinthMat = col('#C8C3B8', 0.92, 0.02);
  const flagMat = React.useMemo(() => {
    const m = tm(K + 'fmat', flagT(), { rough: 0.78, noBump: true });
    m.side = THREE.DoubleSide;
    return m;
  }, []);

  const flagGeo = React.useMemo(() => {
    const geo = new THREE.PlaneGeometry(1.65, 1.1, 16, 4);
    const pos = geo.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i) + 0.825; // 0 at pole -> 1.65 at fly
      const wave = Math.sin(x * 3.8) * 0.09 * (x / 1.65);
      const droop = -0.06 * (x / 1.65) * (x / 1.65);
      pos.setX(i, x);
      pos.setY(i, pos.getY(i) + droop);
      pos.setZ(i, wave);
    }
    geo.computeVertexNormals();
    return geo;
  }, []);

  return (
    <group position={p}>
      {/* Concrete plinth base */}
      <RBox p={[0, 0.14, 0]} a={[0.68, 0.28, 0.68]} m={plinthMat} r={0.03} />
      <RBox p={[0, 0.52, 0]} a={[0.24, 0.55, 0.24]} m={poleMat} r={0.02} />
      {/* Tall galvanized pole */}
      <Post p={[0, 0.2, 0]} h={height} top={0.032} foot={0.058} m={poleMat} />
      {/* Silver top finial */}
      <mesh position={[0, height + 0.24, 0]} material={poleMat}>
        <sphereGeometry args={[0.07, 12, 10]} />
      </mesh>
      {/* Rippling Namibian flag */}
      {flag && (
        <mesh position={[0.04, height - 0.45, 0]} geometry={flagGeo} material={flagMat} castShadow />
      )}
    </group>
  );
};

export default Model;
