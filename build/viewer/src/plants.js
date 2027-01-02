// Procedural trees: branch skeleton + leaf cards near the camera, impostors rendered from the same mesh far away.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const rnd = s => () => ((s = Math.imul(s ^ (s >>> 15), 2246822519) + 0x9e3779b9 | 0), ((s ^ (s >>> 13)) >>> 0) / 4294967296);

function leafTexture(kind) {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'), r = rnd(kind * 91 + 7);
  g.translate(256, 256);
  if (kind === 1) { // conifer spray
    for (let b = 0; b < 9; b++) {
      g.save(); g.rotate(-1.15 + b * .29 + (r() - .5) * .1); g.strokeStyle = '#4a3b28'; g.lineWidth = 4; g.beginPath(); g.moveTo(0, 200); g.lineTo(0, -210); g.stroke();
      for (let i = 0; i < 90; i++) { const y = 190 - i * 4.4, l = 34 + r() * 22, v = 62 + r() * 62; g.strokeStyle = `rgb(${v * .78},${v},${v * .42})`; g.lineWidth = 4.5; for (const s of [-1, 1]) { g.beginPath(); g.moveTo(0, y); g.lineTo(s * l, y - 26 - r() * 10); g.stroke(); } }
      g.restore();
    }
  } else {
    const n = kind === 2 ? 170 : 210;
    for (let i = 0; i < n; i++) {
      const a = r() * 6.28, d = Math.sqrt(r()) * 212, x = Math.cos(a) * d, y = Math.sin(a) * d, L = kind === 2 ? 40 + r() * 16 : 24 + r() * 15, W = L * (kind === 2 ? .34 : .5), v = 74 + r() * 80;
      g.save(); g.translate(x, y); g.rotate(r() * 6.28); g.fillStyle = kind === 2 ? `rgb(${v * .52},${v * .82},${v * .38})` : `rgb(${v * .74},${v},${v * .34})`;
      g.beginPath(); g.moveTo(-L, 0); g.quadraticCurveTo(0, -W * 1.4, L, 0); g.quadraticCurveTo(0, W * 1.4, -L, 0); g.fill(); g.strokeStyle = 'rgba(220,235,170,.25)'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(-L, 0); g.lineTo(L, 0); g.stroke(); g.restore();
    }
  }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}

function limb(a, b, r0, r1, n = 5) {
  const d = b.clone().sub(a), g = new THREE.CylinderGeometry(r1, r0, d.length(), n, 1, true);
  g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize())); g.translate(...a.clone().add(b).multiplyScalar(.5)); return g;
}
function cards(list, centre, squash) { // list: [pos, size]; normals bend away from the crown centre
  const P = [], N = [], U = [], I = [], q = new THREE.Quaternion(), e = new THREE.Euler(), r = rnd(5); let k = 0;
  for (const [p, s, ex] of list) {
    e.set(ex ? ex[0] : (r() - .5) * 2.4, ex ? ex[1] : r() * 6.28, ex ? ex[2] : (r() - .5) * 1.4); q.setFromEuler(e);
    const n = p.clone().sub(centre); n.y *= squash; n.normalize(); n.y += .35; n.normalize();
    for (const [x, y] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const v = new THREE.Vector3(x * s, y * s, 0).applyQuaternion(q).add(p); P.push(...v); N.push(...n); U.push((x + 1) / 2, (y + 1) / 2); }
    I.push(k, k + 1, k + 2, k, k + 2, k + 3); k += 4;
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setIndex(I); return g;
}
const V = (x, y, z) => new THREE.Vector3(x, y, z);

function species(kind) { // unit: metres at scale 1
  const r = rnd(kind * 17 + 3), L = [], W = [];
  if (kind === 0) { // oak / beech, ~17 m
    const H = 17, c = V(0, 10.4, 0); W.push(limb(V(0, -.6, 0), V(.2, 4.6, .1), .48, .34, 9));
    const grow = (p, d, len, rad, dep) => {
      const q = p.clone().add(d.clone().multiplyScalar(len)); W.push(limb(p, q, rad, rad * .66, dep > 1 ? 6 : 4));
      if (dep === 0) return;
      const n = dep === 3 ? 5 : 3; for (let i = 0; i < n; i++) { const a = r() * 6.28 + i * 6.28 / n, up = dep === 3 ? .55 + r() * .7 : .15 + r() * .75; grow(q, d.clone().multiplyScalar(.75).add(V(Math.cos(a) * .85, up * .6, Math.sin(a) * .85)).normalize(), len * (.68 + r() * .2), rad * .62, dep - 1); }
    };
    grow(V(.2, 4.6, .1), V(0, 1, 0), 2.1, .34, 3); grow(V(.1, 3.7, 0), V(.8, .55, .2).normalize(), 2.6, .2, 2); grow(V(.1, 4, 0), V(-.7, .5, -.5).normalize(), 2.6, .2, 2);
    const lobe = (x, y, z, R, n) => { for (let i = 0; i < n; i++) { const a = r() * 6.28, u = r() * 1.75 - .75, s = Math.sqrt(1 - Math.min(1, u * u)), k = R * (.72 + .33 * r()); L.push([V(x + Math.cos(a) * s * k, y + u * k * .82, z + Math.sin(a) * s * k), .5 + r() * .34]); } };
    lobe(0, 13.2, 0, 3.1, 120); for (let i = 0; i < 6; i++) { const a = i * 1.047 + r() * .4; lobe(Math.cos(a) * 2.9, 11.2 + r() * 1.5, Math.sin(a) * 2.9, 2.5 + r() * .5, 85); } for (let i = 0; i < 6; i++) { const a = i * 1.05 + r() * .5; lobe(Math.cos(a) * 3.3, 4.3 + r(), Math.sin(a) * 3.3, 1.8 + r() * .5, 50); } for (let i = 0; i < 8; i++) { const a = i * .785 + r() * .4, d = 4.1 + r() * .7; lobe(Math.cos(a) * d, 6 + r() * 2.4, Math.sin(a) * d, 2.2 + r() * .6, 72); }
    return { L, W, c, sq: 1, H, w: 7.6 };
  }
  if (kind === 1) { // spruce / fir, ~21 m
    const H = 21; W.push(limb(V(0, -.6, 0), V(0, H, 0), .34, .03, 8));
    for (let y = 1.8; y < H - .3; y += .52) { const R = (1 - y / H) ** .82 * 4.1 + .25, n = Math.max(4, Math.round(R * 2.7)); for (let i = 0; i < n; i++) { const a = r() * 6.28, d = R * (.42 + .5 * r()); L.push([V(Math.cos(a) * d, y - d * .22, Math.sin(a) * d), .55 + R * .19, [-1.05 + (r() - .5) * .4, Math.PI / 2 - a, (r() - .5) * .5]]); } }
    return { L, W, c: V(0, 7, 0), sq: .35, H, w: 5 };
  }
  if (kind === 2) { // rhododendron, ~2.6 m
    for (let i = 0; i < 5; i++) W.push(limb(V(0, -.3, 0), V((r() - .5) * 2, 1.4, (r() - .5) * 2), .05, .02, 4));
    for (let i = 0; i < 210; i++) { const a = r() * 6.28, u = r(), R = 1.75 * (.7 + .3 * r()); const ph = Math.acos(1 - u * 1.05); L.push([V(Math.cos(a) * Math.sin(ph) * R, .35 + Math.max(-.2, Math.cos(ph)) * 2.1 * (.75 + .3 * r()), Math.sin(a) * Math.sin(ph) * R), .34 + r() * .16]); }
    return { L, W, c: V(0, .7, 0), sq: 1, H: 2.9, w: 2.4 };
  }
  const H = 13; W.push(limb(V(0, -.5, 0), V(0, 11, 0), .42, .08, 8)); // big cone yew / lawson cypress
  for (let i = 0; i < 1500; i++) { const y = .5 + (H - .5) * (1 - Math.sqrt(1 - r() * .985)), R = 4.3 * Math.sqrt(Math.max(0, 1 - (y / H) ** 1.7)) * (.78 + .22 * r()), a = r() * 6.28; L.push([V(Math.cos(a) * R, y, Math.sin(a) * R), .55 + r() * .25, [-.25 + (r() - .5) * .5, Math.PI / 2 - a, (r() - .5) * .6]]); }
  return { L, W, c: V(0, 4, 0), sq: .4, H: 13.6, w: 5.2 };
}

export function buildPlants(renderer, trees, scene, wind) {
  const KINDS = [0, 1, 2, 3], NEAR = [70, 90, 240, 12], groups = KINDS.map(() => []);
  trees.forEach(t => groups[t[3]].push(t));
  const near = [], bark = new THREE.MeshStandardMaterial({ color: 0x5b4f41, roughness: 1 }), root = new THREE.Group(); root.name = 'Trees'; scene.add(root);
  // Changing over from mesh to picture, by distance from the eye (height counts less, as in the sort below). Across the band the picture first
  // dithers in behind the whole mesh, then the mesh dithers out: never a hole, never a jump. uE: where the last of the meshes ends.
  const EDGE = 161, edges = KINDS.map(() => ({ value: EDGE })), eye = { value: V(0, 0, 0) } /* not cameraPosition: that is the sun's while shadows are drawn */, fade = (s, uE, mesh) => {
    s.uniforms.uE = uE; s.uniforms.uEye = eye; s.vertexShader = 'uniform float uE; uniform vec3 uEye; varying float vF;\n' + s.vertexShader.replace('#include <begin_vertex>', `vec3 fd=uEye-vec3(instanceMatrix[3]); vF=smoothstep(uE*.65,uE,sqrt(fd.x*fd.x+fd.z*fd.z+.3*fd.y*fd.y));\n#include <begin_vertex>`);
    s.fragmentShader = 'varying float vF;\n' + s.fragmentShader.replace('#include <map_fragment>', `float fn=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); if(${mesh ? 'fn<vF*2.-1.' : 'fn>=vF*2.'}) discard;\n#include <map_fragment>`);
  };
  const sway = (m, amp, uE) => { m.onBeforeCompile = s => { fade(s, uE, true); s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', 'vec3 normal=normalize(vNormal), nonPerturbedNormal=normal;'); /* both sides of a leaf card take the light of the crown, as the picture does */ s.uniforms.uT = wind; s.vertexShader = 'uniform float uT;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec3 ip=vec3(instanceMatrix[3]); float ph=uT*1.3+ip.x*.3+ip.z*.2; transformed.xz+=vec2(sin(ph+position.y*.6),cos(ph*.8+position.x))*${amp}*position.y;`); }; return m; };
  const still = (m, uE) => { m.onBeforeCompile = s => fade(s, uE, true); return m; };
  KINDS.forEach(k => {
    const sp = species(k), tex = leafTexture(k), lg = cards(sp.L, sp.c, sp.sq), wg = mergeGeometries(sp.W.map(g => g.toNonIndexed()));
    const lm = sway(new THREE.MeshStandardMaterial({ map: tex, alphaTest: .42, side: THREE.DoubleSide, roughness: 1 }), '.0035', edges[k]);
    // ---- impostor: albedo + coverage captured once with flat light
    const rt = new THREE.WebGLRenderTarget(512, 1024, { samples: 4, type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    const s2 = new THREE.Scene(), a = new THREE.Mesh(lg, new THREE.MeshLambertMaterial({ map: tex, alphaTest: .42, side: THREE.DoubleSide })), b = new THREE.Mesh(wg, new THREE.MeshLambertMaterial({ color: 0x5b4f41 }));
    s2.add(a, b, new THREE.HemisphereLight(0xffffff, 0x8f8f8f, 2.6)); const cam = new THREE.OrthographicCamera(-sp.w, sp.w, sp.H + .4, -.4, .1, 60); cam.position.z = 30;
    const tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping; renderer.setRenderTarget(rt); renderer.setClearColor(k === 1 ? 0x26351c : 0x35461f, 0); renderer.clear(); renderer.render(s2, cam); renderer.setRenderTarget(null); renderer.toneMapping = tm;
    const quads = [0].map(an => { const g = new THREE.PlaneGeometry(sp.w * 2, sp.H + .8); g.translate(0, (sp.H + .8) / 2 - .4, 0); g.rotateY(an); const n = g.attributes.normal, p = g.attributes.position; for (let i = 0; i < n.count; i++) { const v = V(p.getX(i) * .16, .75, p.getZ(i) * .16 + .0001).normalize(); n.setXYZ(i, v.x, v.y, v.z); } return g; });
    const fm = new THREE.MeshStandardMaterial({ color: new THREE.Color().setScalar([1, 1, 1.6, 1.6][k]) /* as bright as the mesh */, map: rt.texture, alphaTest: .33, side: THREE.DoubleSide, roughness: 1 }), G = groups[k], far = new THREE.InstancedMesh(mergeGeometries(quads), fm, G.length);
    fm.onBeforeCompile = s => { fade(s, edges[k], false); s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
      vec3 c0=vec3(instanceMatrix[3]); vec2 sc=vec2(length(vec3(instanceMatrix[0])),length(vec3(instanceMatrix[1]))); vec3 tc=normalize(cameraPosition-c0), rt=normalize(vec3(tc.z,0.,-tc.x)), cu=normalize(cross(tc,rt)), up2=normalize(mix(vec3(0.,1.,0.),cu,.55));
      vec3 wp=rt*position.x*sc.x+up2*position.y*sc.y; if(vF<=0.) wp=vec3(0.); /* the whole tree is a mesh */ transformed=wp;`)
      .replace('#include <beginnormal_vertex>',`vec3 tc0=normalize(cameraPosition-vec3(instanceMatrix[3])), r0_=normalize(vec3(tc0.z,0.,-tc0.x)); vec3 objectNormal=normalize(r0_*(uv.x-.5)*1.7+vec3(0.,1.,0.)*(uv.y*1.3-.1)+tc0*.55);`)
      .replace('#include <defaultnormal_vertex>','vec3 transformedNormal=normalMatrix*objectNormal;')
      .replace('#include <project_vertex>','vec4 mvPosition=viewMatrix*vec4(c0+transformed,1.); gl_Position=projectionMatrix*mvPosition;')
      .replace('#include <worldpos_vertex>','vec4 worldPosition=vec4(c0+transformed,1.);'); };
    const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), up = V(0, 1, 0), col = new THREE.Color(), base = [];
    G.forEach((t, i) => {
      const h = t[4] * (k === 1 ? 1.05 : k === 0 ? 1 : 1); m4.compose(V(t[0], t[2] - .05, -t[1]), q.setFromAxisAngle(up, t[5] * 6.28), V(h * (.9 + t[5] * .25), h * (.88 + ((t[5] * 7.3) % 1) * .3), h * (.9 + t[5] * .25))); far.setMatrixAt(i, m4);
      const v = .78 + ((t[5] * 13.7) % 1) * .42, au = k === 0 && ((t[5] * 31.1) % 1) > .8 ? .35 : 0; col.setRGB(Math.min(1.45, v * (1 + au)), v, v * (1 - au * .6)); if (k === 2 && t[0] > 27 && t[0] < 37 && t[1] > 0 && t[1] < 24 && (t[5] * 17.3) % 1 > .6) col.setRGB(1.5, .3, .42); /* red among the green on the east bank, fly2_040 */ far.setColorAt(i, col); base.push(col.clone());
    });
    far.frustumCulled = false; far.receiveShadow = false; far.renderOrder = 1; root.add(far);
    const nl = new THREE.InstancedMesh(lg, lm, NEAR[k]), nw = new THREE.InstancedMesh(wg, still(bark.clone(), edges[k]), NEAR[k]); for (const n of [nl, nw]) { n.castShadow = n.receiveShadow = true; n.frustumCulled = false; n.count = 0; n.renderOrder = 1; root.add(n); } nl.setColorAt(0, col);
    nl.customDepthMaterial = still(new THREE.MeshDepthMaterial({ map: tex, alphaTest: .42 }), edges[k]); nw.customDepthMaterial = still(new THREE.MeshDepthMaterial(), edges[k]); // the shadow thins out with its tree
    near.push({ G, far, nl, nw, base, cur: [], n: NEAR[k], H: sp.H, w: sp.w, seen: 0, key: null });
  });
  // near trees: matrices are kept with the ones in view first, so the picture draws only those while the shadow map still gets all of them
  const m4 = new THREE.Matrix4(), last = V(1e9, 0, 0), fr = new THREE.Frustum(), pv = new THREE.Matrix4(), ball = new THREE.Sphere();
  for (const s of near) for (const n of [s.nl, s.nw]) { n.onBeforeShadow = () => { n.count = s.cur.length; }; n.onAfterShadow = () => { n.count = s.seen; }; }
  const STEP = 3; root.userData.edges = edges; // for tests
  root.userData.update = (p, force, cam) => {
    eye.value.copy(p);
    if (force || p.distanceTo(last) >= STEP) {
      last.copy(p);
      for (const s of near) {
        const d = []; for (let i = 0; i < s.G.length; i++) { const t = s.G[i], e = (t[0] - p.x) ** 2 + (t[1] + p.z) ** 2 + (t[2] - p.y) ** 2 * .3; if (e < EDGE * EDGE) d.push([e, i]); }
        d.sort((a, b) => a[0] - b[0]); s.cur = d.slice(0, s.n).map(e => e[1]); s.key = null; s.edge = (d.length > s.n ? Math.sqrt(d[s.n][0]) : EDGE) - STEP; // every tree nearer than this has a mesh until the next sort
      }
    }
    if (cam) fr.setFromProjectionMatrix(pv.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse));
    near.forEach((s, k) => { const u = edges[k]; u.value = force ? s.edge : Math.min(s.edge, u.value + (s.edge - u.value) * .06); }); // may grow slowly, must shrink at once
    for (const s of near) {
      const vis = [], rest = []; for (const i of s.cur) { const t = s.G[i], h = t[4] * 1.2; ball.center.set(t[0], t[2] + s.H * h * .5, -t[1]); ball.radius = Math.hypot(s.H * .5, s.w) * h; (!cam || fr.intersectsSphere(ball) ? vis : rest).push(i); }
      s.seen = s.nl.count = s.nw.count = vis.length; const key = vis.join(); if (key === s.key) continue; s.key = key;
      vis.concat(rest).forEach((i, j) => { s.far.getMatrixAt(i, m4); s.nl.setMatrixAt(j, m4); s.nw.setMatrixAt(j, m4); s.nl.setColorAt(j, s.base[i]); }); s.nl.instanceMatrix.needsUpdate = s.nw.instanceMatrix.needsUpdate = s.nl.instanceColor.needsUpdate = true;
    }
  };
  return root;
}
