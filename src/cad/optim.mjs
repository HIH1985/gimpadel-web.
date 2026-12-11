import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { weld, simplify, meshopt, dedup, prune } from '@gltf-transform/functions';
import { MeshoptSimplifier, MeshoptEncoder } from 'meshoptimizer';
import fs from 'fs';
const [,, inp, panels, out, err, extra] = process.argv;   // extra: JSON opcional que se añade a las extras de la escena
await MeshoptSimplifier.ready; await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(inp);
await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: 0, error: +err }), dedup(), prune(),
  meshopt({ encoder: MeshoptEncoder, level: 'medium' }));
doc.getRoot().listScenes()[0].setExtras({ signs: { x: [-1.48, 1.48], y: 2.51 }, panels: JSON.parse(fs.readFileSync(panels)).map(p => ({ min: p.min, max: p.max, door: /puerta/.test(p.n) })), ...JSON.parse(extra || '{}') });
for (const m of doc.getRoot().listMeshes()) console.log(m.getName(), m.listPrimitives()[0].getIndices().getCount() / 3, 'tris');
await io.write(out, doc);
console.log('bytes', fs.statSync(out).size);
