// Turns the loaded house into a few plain draws: one mesh per (layer, material), cut into ~16 m blocks when large so what is out of view is skipped,
// in the picture and in the shadow map. Repeated parts and door leaves are written into the same blocks; a moving leaf rewrites only its own vertices.
// (BatchedMesh and per-part instancing were tried: slower here, their per-draw set-up costs more than the vertices saved.)
// Layer switches still work because each block hangs under the layer's own node.
import * as THREE from 'three';
const CELL = 16, BIG = 12000; // metres; triangles in a (layer, material) before it is worth cutting up
// parts: [{ mesh, layer (Object3D), light (0..1, used when the mesh has no baked colours), door (or null) }]
export function merge(parts, materialFor) {
  const sets = new Map(), v = new THREE.Vector3(), stats = { meshes: 0, tris: 0, vertices: 0 }, ghosts = [], indoor = []; merge.ghosts = ghosts; merge.indoor = indoor;
  for (const q of parts) { const k = q.layer.uuid + q.mesh.material.uuid + !!q.inside; if (!sets.has(k)) sets.set(k, { layer: q.layer, mat: q.mesh.material, list: [], tris: 0, inside: !!q.inside }); const s = sets.get(k); s.list.push(q); s.tris += (q.mesh.geometry.index || q.mesh.geometry.attributes.position).count / 3; }
  for (const { layer, mat, list, tris, inside } of sets.values()) {
    const blocks = new Map(), glass = /glass/i.test(mat.name), inv = new THREE.Matrix4().copy(layer.matrixWorld).invert(), M = new THREE.Matrix4(), N3 = new THREE.Matrix3();
    const at = (x, z) => { const k = tris > BIG ? `${Math.floor(x / CELL)},${Math.floor(z / CELL)}` : ''; if (!blocks.has(k)) blocks.set(k, { runs: [], nv: 0, ni: 0 }); return blocks.get(k); };
    for (const q of list) { // sort each part's triangles into blocks (a door leaf stays whole)
      const g = q.mesh.geometry, P = g.attributes.position, ix = g.index ? g.index.array : Uint32Array.from({ length: P.count }, (_, i) => i), by = new Map(), e = q.mesh.matrixWorld;
      if (tris <= BIG || q.door) { v.setFromMatrixPosition(e); by.set(at(v.x, v.z), ix); }
      else for (let t = 0; t < ix.length; t += 3) { v.fromBufferAttribute(P, ix[t]).applyMatrix4(e); const b = at(v.x, v.z); if (!by.has(b)) by.set(b, []); by.get(b).push(ix[t], ix[t + 1], ix[t + 2]); }
      for (const [b, I] of by) { const map = new Map(); for (const i of I) if (!map.has(i)) map.set(i, map.size); b.runs.push({ q, I, map, at: b.nv }); b.nv += map.size; b.ni += I.length; }
    }
    for (const b of blocks.values()) {
      const p = new Float32Array(b.nv * 3), n = new Int8Array(b.nv * 4), u = new Float32Array(b.nv * 2), c = new Uint8Array(b.nv * 4).fill(255), X = b.nv > 65535 ? new Uint32Array(b.ni) : new Uint16Array(b.ni); let w = 0; const doors = [];
      for (const { q, I, map, at: o } of b.runs) {
        const { position: P, normal: N, uv: U, color: C } = q.mesh.geometry.attributes, flat = Math.round(Math.sqrt(q.light) * 255), flip = q.mesh.matrixWorld.determinant() < 0; M.multiplyMatrices(inv, q.mesh.matrixWorld); N3.getNormalMatrix(M); let j = o;
        for (const i of map.keys()) {
          v.fromBufferAttribute(P, i).applyMatrix4(M).toArray(p, j * 3); if (N) { v.fromBufferAttribute(N, i).applyMatrix3(N3).normalize(); n[j * 4] = Math.round(v.x * 127); n[j * 4 + 1] = Math.round(v.y * 127); n[j * 4 + 2] = Math.round(v.z * 127); } if (U) { u[j * 2] = U.getX(i); u[j * 2 + 1] = U.getY(i); }
          if (!glass) for (let k = 0; k < 3; k++) c[j * 4 + k] = C ? Math.round(C.getComponent(i, k) * 255) : flat; j++;
        }
        for (let t = 0; t < I.length; t += 3) { X[w++] = o + map.get(I[t]); X[w++] = o + map.get(I[t + (flip ? 2 : 1)]); X[w++] = o + map.get(I[t + (flip ? 1 : 2)]); }
        if (q.ghost) ghosts.push({ g: b, from: o, count: map.size }); if (q.door) doors.push({ d: q.door, from: o, count: map.size });
      }
      const g = new THREE.BufferGeometry(); for (const [k, a, s, z] of [['position', p, 3], ['normal', n, 4, true], ['uv', u, 2], ['color', c, 4, true]]) g.setAttribute(k, new THREE.BufferAttribute(a, s, z)); g.setIndex(new THREE.BufferAttribute(X, 1)); g.computeBoundingSphere(); for (const h of ghosts) if (h.g === b) h.g = g; if (doors.length) g.boundingSphere.radius += 1.5;
      const o = new THREE.Mesh(g, materialFor(mat)); o.name = `${layer.name}_${mat.name}`; o.castShadow = !glass; o.receiveShadow = true; o.matrixAutoUpdate = false; layer.add(o); if (inside) indoor.push(o); o.updateMatrixWorld(true); stats.meshes++; stats.tris += b.ni / 3; stats.vertices += b.nv;
      for (const { d, from, count } of doors) (d.parts ||= []).push({ g, from, count, p: p.slice(from * 3, (from + count) * 3), n: n.slice(from * 4, (from + count) * 4), inv });
    }
  }
  return stats;
}
const D = new THREE.Matrix4(), DN = new THREE.Matrix3(), v = new THREE.Vector3();
export function moveLeaf(door, turn) { // turn: world matrix that carries the shut leaf to where it now stands
  for (const { g, from, count, p, n, inv } of door.parts || []) {
    D.multiplyMatrices(inv, turn).multiply(new THREE.Matrix4().copy(inv).invert()); DN.getNormalMatrix(D); const P = g.attributes.position, N = g.attributes.normal;
    for (let i = 0; i < count; i++) { v.fromArray(p, i * 3).applyMatrix4(D).toArray(P.array, (from + i) * 3); v.fromArray(n, i * 4).applyMatrix3(DN).normalize(); N.array[(from + i) * 4] = v.x * 127; N.array[(from + i) * 4 + 1] = v.y * 127; N.array[(from + i) * 4 + 2] = v.z * 127; }
    for (const [a, k] of [[P, 3], [N, 4]]) { a.addUpdateRange(from * k, count * k); a.needsUpdate = true; }
  }
}
