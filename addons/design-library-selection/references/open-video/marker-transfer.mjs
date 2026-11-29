// Original synthetic marker transfer for the Higgsfield Video Engineer JSON scene API.
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const directory = process.argv[2];
if (!directory) throw new Error('Usage: node marker-transfer.mjs FRAME_DIRECTORY');
mkdirSync(directory, { recursive: false });

for (let frame = 0; frame < 16; frame++) {
  const progress = Math.min(frame / 11, 1);
  const x = -1.05 + 2.1 * progress;
  const scene = {
    version: 1,
    render: { width: 384, height: 216, spp: 16, maxBounces: 4,
      post: { tonemap: 'agx', exposure: 0.15 } },
    camera: { position: [0, 1.55, 4.5], target: [0, 0.45, 0], fov: 35 },
    materials: [
      { baseColor: [0.065, 0.13, 0.20], roughness: 0.9 },
      { baseColor: [0.94, 0.15, 0.015], roughness: 0.75 },
      { baseColor: [0.11, 0.36, 0.45], roughness: 0.6 },
    ],
    meshes: [
      { name: 'floor', primitive: 'box', size: [18, 0.1, 18], materials: [0] },
      { name: 'marker', primitive: 'sphere', radius: 0.33, segments: 24, rings: 12, materials: [1] },
      { name: 'dock', primitive: 'box', size: [0.74, 0.14, 0.74], materials: [2] },
      { name: 'rail', primitive: 'box', size: [2.15, 0.05, 0.30], materials: [2] },
    ],
    instances: [
      { mesh: 0, position: [0, -0.05, 0] },
      { mesh: 1, position: [x, 0.48, 0] },
      { mesh: 2, position: [-1.05, 0.07, 0] },
      { mesh: 2, position: [1.05, 0.07, 0] },
      { mesh: 3, position: [0, 0.025, 0] },
    ],
    lights: [
      { type: 'rect', position: [-1.7, 3.1, 2.5], target: [0, 0.4, 0],
        size: [2.1, 2.1], color: [1, 0.95, 0.87], intensity: 7 },
      { type: 'rect', position: [1.3, 1.9, -1.9], target: [0, 0.4, 0],
        size: [0.9, 0.9], color: [0.72, 0.86, 1], intensity: 5, visible: false },
    ],
    environment: { type: 'color', color: [0.07, 0.09, 0.13], intensity: 1 },
  };
  writeFileSync(join(directory, `frame-${String(frame).padStart(4, '0')}.json`), JSON.stringify(scene));
}
