// The estate beyond the house: stream and river, roads, front drive, front gate, title lines and names. Data: land.json "estate" (work/estate.py).
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { LineSegments2 } from 'three/addons/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/addons/lines/LineSegmentsGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';
import { driveGLSL, gravelGLSL } from './gravel.js';
import { garden } from './garden.js';
const CELL = 24, DEPTH = .6, key = (x, y) => Math.floor(x / CELL) * 100003 + Math.floor(y / CELL), sm = (a, b, t) => { t = Math.min(1, Math.max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t); };
let D = null, segs = new Map(), wideMap = false;
const near = (x, y) => { // nearest stretch of each river: [distance past the water's edge, water level]
  const l = D && segs.get(key(x, y)); if (!l) return null; let out = null;
  for (const [ax, ay, az, dx, dy, dz, n, hw] of l) { const t = Math.min(1, Math.max(0, ((x - ax) * dx + (y - ay) * dy) / n)), d = Math.hypot(x - ax - dx * t, y - ay - dy * t) - hw; if (!out || d < out[0]) out = [d, az + dz * t]; } return out;
};
export const estate = {
  load(L) { // before anything asks for a ground height
    D = L.estate; segs = new Map(); if (!D) return;
    for (const r of D.rivers) for (let i = 0; i + 1 < r.pts.length; i++) { const [ax, ay, az] = r.pts[i], [bx, by, bz] = r.pts[i + 1], s = [ax, ay, az, bx - ax, by - ay, bz - az, (bx - ax) ** 2 + (by - ay) ** 2 || 1, r.hw], ks = new Set(); for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) ks.add(key(ax + u * CELL, ay + v * CELL)); for (const k of ks) { if (!segs.has(k)) segs.set(k, []); segs.get(k).push(s); } }
  },
  bed(x, y, z) { const q = near(x, y); return !q || q[0] > 4.5 ? z : z + (Math.min(z, q[1] - DEPTH) - z) * (1 - sm(-1, 4.5, q[0])); }, // ground height with the river bed cut in
  sink(x, y) { const q = near(x, y); return q && q[0] < 6.5 ? -4 : 0; }, // the coarse ground mesh ducks under the fine river strip
  deck(x, y) { if (D) for (const b of D.bridges) { const dx = b[2] - b[0], dy = b[3] - b[1], l = Math.hypot(dx, dy), u = ((x - b[0]) * dx + (y - b[1]) * dy) / l, v = ((x - b[0]) * dy - (y - b[1]) * dx) / l; if (u >= -.01 && u <= l + .01 && Math.abs(v) < b[4] / 2 + .3) return b.z0 + (b.z1 - b.z0) * u / l; } return -1e3; },
  async build({ L, scene, add, W, groundZ, wind, tex, ground, stone, wallBox }) {
    if (!D) return; const top = (x, y) => Math.max(groundZ(x, y), estate.deck(x, y)); for (const b of D.bridges) { b.z0 = groundZ(b[0], b[1]) + .06; b.z1 = groundZ(b[2], b[3]) + .06; }
    // a strip swept along a line: offs = sideways offsets, zf = height at a point; uv = (metres sideways, metres along)
    const strip = (pts, offs, zf, attr) => {
      const n = pts.length, m = offs.length, p = [], u = [], k = [], I = []; let s = 0;
      for (let i = 0; i < n; i++) { const a = pts[Math.max(0, i - 1)], b = pts[Math.min(n - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = -(b[1] - a[1]) / l, ny = (b[0] - a[0]) / l; if (i) s += Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); for (const o of offs) { const x = pts[i][0] + nx * o, y = pts[i][1] + ny * o; p.push(x, zf(x, y, o, i), -y); u.push(o, s); if (attr) k.push(...attr); } }
      for (let i = 0; i + 1 < n; i++) for (let j = 0; j + 1 < m; j++) { const a = i * m + j, c = a + m; I.push(a, a + 1, c, a + 1, c + 1, c); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); if (attr) g.setAttribute('kd', new THREE.Float32BufferAttribute(k, 2)); g.setIndex(I); g.computeVertexNormals(); if (g.attributes.normal.getY(0) < 0) { g.index.array.reverse(); g.computeVertexNormals(); } return g;
    };
    // ---------- river: bed and banks in the ground's own material, water above
    const beds = [], wet = [];
    for (const r of D.rivers) { const h = r.hw, half = [0, h * .6, h - .5, h + .3, h + 1.2, h + 2.2, h + 3.3, h + 4.6, h + 7, h + 10.5, h + 14.5], offs = [...half.slice(1).reverse().map(v => -v), ...half]; beds.push(strip(r.pts, offs, (x, y, o) => groundZ(x, y) + (Math.abs(o) > h + 14 ? -.15 : Math.abs(o) > h + 5 ? .05 : 0))); wet.push(strip(r.pts, [-h - 1.4, -h * .5, 0, h * .5, h + 1.4], (x, y, o, i) => r.pts[i][2])); }
    add('TerrainRiver', mergeGeometries(beds), ground);
    const wm = new THREE.MeshStandardMaterial({ color: 0x2a2010, roughness: .16, transparent: true, opacity: .9, envMapIntensity: .3, depthWrite: false });
    wm.onBeforeCompile = s => { s.uniforms.uT = wind; s.vertexShader = 'varying vec2 vS; varying vec3 vQ;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvS=uv; vQ=position;').replace('#include <uv_pars_vertex>', '#include <uv_pars_vertex>\n#ifndef USE_UV\n#endif'); s.fragmentShader = 'varying vec2 vS; varying vec3 vQ; uniform float uT;\n' + s.fragmentShader.replace('#include <normal_fragment_maps>', `vec2 w=vec2(vS.x*2.1,vS.y*1.2-uT*1.1); float nr=1.-smoothstep(15.,90.,distance(cameraPosition,vQ));
      vec2 g=vec2(sin(w.x*3.1+sin(w.y*1.7)*1.4),cos(w.y*2.9+sin(w.x*2.3+uT*.6)*1.6))*.05+vec2(sin(w.x*7.3+w.y*5.1+uT*.9),cos(w.y*8.7-w.x*4.3))*.022; normal=normalize(normal+(viewMatrix*vec4(g.x,0.,g.y,0.)).xyz*nr);`); };
    { const f = wm.onBeforeCompile; wm.onBeforeCompile = s => { f(s); s.fragmentShader = s.fragmentShader.replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectSpecular*=vec3(.2,.22,.17);'); }; } // a stream under trees mirrors leaves, not open sky
    const water = add('Water', mergeGeometries(wet), wm); water.renderOrder = 3;
    // ---------- roads and drive: painted strips a few centimetres over the ground, soft at the edges
    const rm = new THREE.MeshStandardMaterial({ roughness: .95, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -24 });
    rm.onBeforeCompile = s => {
      for (const k of ['sd', 'gd', 'vd', 'vn']) s.uniforms[k] = { value: tex[k] }; s.uniforms.dm = { value: tex.dm }; s.vertexShader = 'attribute vec2 kd; varying vec2 vS,vK; varying vec3 vQ;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvS=uv; vK=kd; vQ=position;');
      s.fragmentShader = `varying vec2 vS,vK; varying vec3 vQ; uniform sampler2D sd,gd; vec3 rN;\n${driveGLSL(L.drive)}${gravelGLSL} vec3 dt(vec2 p){ return texture2D(sd,p).rgb/max(textureLod(sd,p,10.).rgb,vec3(.02)); }
        float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5);} float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+1.),f.x),f.y);}\n` + s.fragmentShader.replace('#include <map_fragment>', `
        vec2 q=vQ.xz; float e=vK.x-abs(vS.x), n=ns(q*1.7)*.6+ns(q*5.3)*.4, tr=exp(-pow((abs(vS.x)-.78)/.3,2.)), big=ns(q*.13); vec3 c;
        rN=vec3(0.); if(vK.y>.5){ vec2 pl=vec2(vQ.x,-vQ.z); if(pl.x>${(L.drive[0] + 1.8).toFixed(1)}&&pl.y>${(L.drive[1] + 1.8).toFixed(1)}&&pl.x<${(L.drive[2] - 1.8).toFixed(1)}&&pl.y<${(L.drive[3] - 1.8).toFixed(1)}) discard; /* laps a little over the painted lane, which looks the same */ c=gravel(pl,vec3(.147,.155,.122),vec3(.10,.135,.022),e,abs(vS.x),step(2.3,vK.x*2.)*step(vK.x,4.),sd,gd,rN); rN.xy*=1.-smoothstep(30.,140.,distance(cameraPosition,vQ)); diffuseColor.a=gEdge(pl,e-.1); }
        else { c=vec3(.088,.088,.086)*mix(vec3(1.),dt(q*1.3),.38)*(.85+.32*big)*(1.+.16*exp(-pow((abs(abs(vS.x)-vK.x*.5)-.72)/.28,2.))); c=mix(c,vec3(.052),smoothstep(.72,.78,ns(q*.31+9.))*.5)*(1.+(h1(floor(q*60.))-.5)*.35*(1.-smoothstep(5.,25.,distance(cameraPosition,vQ)))); diffuseColor.a=smoothstep(0.,.2,e-n*.12); }
        diffuseColor.rgb=c;`).replace('#include <normal_fragment_maps>', 'normal=normalize(normal+(viewMatrix*vec4(rN.x*.9,0.,-rN.y*.9,0.)).xyz);');
    };
    const rs = D.roads.map(r => { const h = r.w / 2, g = r.kind === 'gravel' ? 1 : 0; return strip(r.pts.slice(0, r.n) /* the front drive stops at the gravel mouth outside its gate */, [-h, -h * .5, 0, h * .5, h], (x, y, o) => top(x, y) + .07 + (g ? 0 : .04 * (1 - Math.abs(o) / h)), [h, g]); });
    { const a = D.apron, s = new THREE.ShapeGeometry(new THREE.Shape(a.map(p => new THREE.Vector2(...p)))), p = s.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i); p.setXYZ(i, x, groundZ(x, y) + .06, -y); } s.deleteAttribute('uv'); s.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(p.count * 2).fill(3), 2)); s.setAttribute('kd', new THREE.Float32BufferAttribute(Array.from({ length: p.count }, () => [9, 1]).flat(), 2)); s.computeVertexNormals(); rs.unshift(s); }
    const roads = add('Roads', mergeGeometries(rs), rm); roads.renderOrder = 3;
    // ---------- things that stand up. box(length, height, thickness) centred on x, y with its foot at z, turned to run along (ux, uy)
    const solid = (n, list, mat, hard = true) => { if (!list.length) return; const o = add(n, mergeGeometries(list.map(g => g.index ? g.toNonIndexed() : g)), mat); o.castShadow = true; if (hard) { const g = new THREE.BufferGeometry(); g.setAttribute('position', o.geometry.attributes.position.clone()); g.setIndex([...Array(g.attributes.position.count).keys()]); W.add(g); } return o; };
    const box = (l, h, t, x, y, z, ux, uy, tilt = 0) => { const g = new THREE.BoxGeometry(l, h, t); if (tilt) g.rotateZ(tilt); g.rotateY(Math.atan2(uy, ux)); g.translate(x, z + h / 2, -y); return g; };
    const std = (c, r = .85) => new THREE.MeshStandardMaterial({ color: c, roughness: r }), white = std(0xe9e8e0, .7), old = std(0xb9b4a2, .9), granite = std(0x9b978c, .95), G = D.gate, T = G.t, U = [T[1], -T[0]], at = (u, v = 0) => [G.c[0] + U[0] * u + T[0] * v, G.c[1] + U[1] * u + T[1] * v];
    const slabs = [], par = []; for (const b of D.bridges) { const dx = b[2] - b[0], dy = b[3] - b[1], l = Math.hypot(dx, dy), g = new THREE.BoxGeometry(l + .6, .35, b[4]), sl = Math.atan2(b.z1 - b.z0, l); g.rotateZ(sl); g.rotateY(Math.atan2(dy, dx)); g.translate((b[0] + b[2]) / 2, (b.z0 + b.z1) / 2 - .175, -(b[1] + b[3]) / 2); slabs.push(g); for (const s of [-1, 1]) {
      // wide bridge: solid parapet. Narrow one: hand rail, mid rail and posts standing on the deck, at most 1.8 m apart
      const wide = b[4] > 4, n = Math.ceil((l - .2) / 1.8), bits = wide ? [[l, .9, .35, 0, .45]] : [[l, .12, .08, 0, 1], [l, .07, .05, 0, .55], ...Array.from({ length: n + 1 }, (_, i) => [.1, 1.1, .1, (i / n - .5) * (l - .2), .5])];
      for (const [bl, h, t, x, y] of bits) { const q = new THREE.BoxGeometry(bl, h, t); q.translate(x, y, s * (b[4] / 2 - .1)); q.rotateZ(sl); q.rotateY(Math.atan2(dy, dx)); q.translate((b[0] + b[2]) / 2, (b.z0 + b.z1) / 2, -(b[1] + b[3]) / 2); par.push(q); }
    } } solid('BridgeDecks', slabs, granite); solid('BridgeSides', par, granite);
    // front gate, from street pictures of August 2026: two white picket leaves, round-topped granite piers, a wicket panel each side, splayed timber fence
    const h = G.w / 2, zg = groundZ(...G.c) + .05, piers = [], posts = [], wh = [], fence = [];
    for (const s of [-1, 1]) { const [x, y] = at(s * (h + .24)), c = new THREE.CylinderGeometry(.24, .25, 1.75, 14), d = new THREE.SphereGeometry(.24, 14, 6, 0, 6.2832, 0, 1.5708); d.scale(1, .55, 1); d.translate(x, zg + 1.36, -y); c.translate(x, zg + .485, -y); piers.push(c, d); }
    // one picket panel in its own frame: x from 0 to w, foot at 0. The lower band carries the crossed lattice
    const panel = (w, H, step = .15) => { const o = [], B = (l, hh, t, x, z, tilt) => { const g = new THREE.BoxGeometry(l, hh, t); if (tilt) g.rotateZ(tilt); g.translate(x, z, 0); o.push(g); }; for (const z of [.08, .44, H - .17]) B(w, .085, .06, w / 2, z); for (const x of [.04, w - .04]) B(.085, H + .02, .07, x, H / 2); const n = Math.round((w - .1) / step); for (let i = 1; i < n; i++) B(.045, H - .44, .03, .05 + (w - .1) * i / n, .44 + (H - .44) / 2); const m = Math.max(2, Math.round(w / .3)); for (let i = 0; i < m; i++) for (const t of [-1, 1]) B(.4, .035, .025, (i + .5) * w / m, .26, t * .78); return o; };
    const put = (gs, x, y, z, ux, uy) => gs.map(g => g.rotateY(Math.atan2(uy, ux)).translate(x, z, -y));
    for (const s of [-1, 1]) { // the leaves open for a walker, like the doors of the house
      const [x, y] = at(s * h), u = [-s * U[0], -s * U[1]], w = h - .015, o = add('GateLeaf', mergeGeometries(panel(w, G.h)), white); o.castShadow = true; const a0 = Math.atan2(u[1], u[0]); o.position.set(x, zg + .04, -y); o.rotation.y = a0;
      W.addDoor({ x, z: -y, ux: u[0], uz: -u[1], w, y0: zg, y1: zg + G.h, swing: 0, move: a => { o.rotation.y = a0 + a; } });
    }
    for (const [k, f] of G.fence.entries()) {
      const s = k ? 1 : -1, p0 = at(s * (h + .49)), e = f[0], l = Math.hypot(e[0] - p0[0], e[1] - p0[1]), u = [(e[0] - p0[0]) / l, (e[1] - p0[1]) / l]; wh.push(...put(panel(l - .08, G.h - .08), ...p0, zg + .04, ...u)); const c = new THREE.CylinderGeometry(.09, .09, 1.6, 10); c.translate(e[0], zg + .68, -e[1]); posts.push(c);
      for (let i = 0; i + 1 < f.length; i++) { const a = f[i], b = f[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1]), v = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], n = Math.max(1, Math.round(L / 2.4)), lift = k ? .42 : .1;
        for (let j = 0; j < n; j++) { const q = t => [a[0] + v[0] * L * t, a[1] + v[1] * L * t], c0 = q(j / n), c1 = q((j + 1) / n), m = q((j + .5) / n), z = groundZ(...m), d = L / n; if (k) wallBox(c0, c1, z - .5, z + .42, .38, posts.wall ??= []); fence.push(box(.1, 1.12, .1, ...c1, z + lift, ...v)); for (const r of [.2, .82]) fence.push(box(d, .07, .05, ...m, z + lift + r, ...v)); const m2 = Math.round(d / .16); for (let g = 1; g < m2; g++) fence.push(box(.04, .95, .028, ...q((j + g / m2) / n), z + lift + .06, ...v)); } }
    }
    solid('GatePiers', piers, granite); solid('GatePosts', [...posts], white); solid('GateWickets', wh, white); solid('GateFence', fence, old);
    const club = posts.wall || [], caps = []; for (const w of D.club) { for (let i = 0; i + 1 < w.length; i++) { const z = groundZ((w[i][0] + w[i + 1][0]) / 2, (w[i][1] + w[i + 1][1]) / 2); wallBox(w[i], w[i + 1], z - .6, z + .95, .45, club); } const e = w[w === D.club[0] ? w.length - 1 : 0], z = groundZ(...e); caps.push(box(.6, 1.35, .6, ...e, z - .1, 1, 0), box(.74, .12, .74, ...e, z + 1.25, 1, 0)); } solid('ClubWalls', club, stone); solid('ClubPiers', caps, granite);
    scene.add(await garden({ D, add, W, groundZ }));
  },
  ui({ scene, $, store, L, groundZ, V }) { // title lines, names, and the panel's Estate section
    if (!D) return; const P = (x, y, z) => V(x, z, -y), lines = new THREE.Group(), names = new THREE.Group(); scene.add(lines, names);
    const mk = (ls, color, dash) => { const p = []; for (const l of ls) for (let i = 0; i + 1 < l.length; i++) for (const [x, y] of [l[i], l[i + 1]]) p.push(x, groundZ(x, y) + .55, -y); const g = new LineSegmentsGeometry().setPositions(p); for (const ghost of [0, 1]) { const m = new LineMaterial({ color, linewidth: ghost ? 2.2 : 3.6, dashed: dash, dashSize: 5, gapSize: 3.5, transparent: true, opacity: ghost ? .45 : 1, depthTest: !ghost, depthWrite: false, toneMapped: false, fog: false }), o = new LineSegments2(g, m); o.computeLineDistances(); o.renderOrder = 8; o.frustumCulled = false; lines.add(o); } }; // the faint copy shows through trees and banks
    mk(D.house, 0xffc400, false); mk(D.others, 0x5fe0ff, true);
    const tag = (t, x, y, up) => { const c = document.createElement('canvas'), g = c.getContext('2d'); g.font = '600 40px -apple-system,sans-serif'; c.width = g.measureText(t).width + 40; c.height = 64; g.font = '600 40px -apple-system,sans-serif'; g.fillStyle = 'rgba(20,23,20,.8)'; g.beginPath(); g.roundRect(0, 0, c.width, 64, 14); g.fill(); g.fillStyle = '#fff'; g.textBaseline = 'middle'; g.fillText(t, 20, 34); const m = new THREE.CanvasTexture(c); m.colorSpace = THREE.SRGBColorSpace; const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: m, sizeAttenuation: false, depthTest: false, depthWrite: false, toneMapped: false, fog: false })); s.scale.set(.042 * c.width / 64, .042, 1); s.position.copy(P(x, y, groundZ(x, y) + up)); s.renderOrder = 9; names.add(s); };
    const mid = (r, t) => r.pts[Math.round((r.pts.length - 1) * t)], C = D.rivers[0], Dy = D.rivers[1]; for (const t of [.25, .62]) tag(C.name, mid(C, t)[0], mid(C, t)[1], 7); tag(Dy.name, ...mid(Dy, .75).slice(0, 2), 7); for (const r of D.roads) if (r.name) tag(r.name, ...mid(r, r.name === 'L3216' ? .72 : r.name === 'R749' ? .12 : .5).slice(0, 2), 6); tag('Front gate', ...D.gate.c, 5); tag('Coollattin House', 12, 12, 26); tag('Walled garden', -495, 4, 9);
    const sw = (id, k, f) => { let on = !!store.get(k, false); const b = $(id), go = () => { b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); f(on); }; b.onclick = () => { on = !on; store.set(k, on); go(); }; go(); };
    sw('eOwn', 'eOwn', v => { lines.visible = v; estate.own = v; $('eKey').hidden = !v; }); sw('eNames', 'eNames', v => { names.visible = v; }); sw('eMap', 'eMap', v => { wideMap = v; });
  },
  spots(groundZ) { if (!D) return []; const z = (x, y, h) => [x, y, groundZ(x, y) + h], g = D.gate.c; return [['Front gate', 'walk', [-818.5, -456.5, 0], z(...g, 1.1)], ['Front drive, on the golf course', 'walk', [-262, -99, 0], z(-316, -145, 1.2)], ['Coolboy Stream', 'walk', [-46.2, 396.5, 0], z(-73, 416, -1)], ['Walled garden, west arch', 'walk', [-560.5, 5, 0], z(-548, 5.24, 2.35)], ['Whole estate', 'fly', [-60, -1130, 640], [-60, -120, -10]]]; },
  view: L => wideMap && D ? { s: Math.min(500 / (L.cover[2] - L.cover[0]), 380 / (L.cover[3] - L.cover[1])), x: (L.cover[0] + L.cover[2]) / 2, y: (L.cover[1] + L.cover[3]) / 2 } : null, // small map showing everything
  map(c, s) { // small map, plan metres
    if (!D) return; const path = p => { c.beginPath(); p.forEach((q, i) => i ? c.lineTo(q[0], q[1]) : c.moveTo(q[0], q[1])); c.stroke(); }; c.lineJoin = 'round';
    for (const r of D.rivers) { c.strokeStyle = '#4d9fd6'; c.lineWidth = Math.max(2 * r.hw, 2.5 / s); path(r.pts); } for (const r of D.roads) { c.strokeStyle = r.kind === 'tar' ? '#c9c9c9' : '#e0c48c'; c.lineWidth = Math.max(r.w, 2 / s); path(r.pts); }
    c.strokeStyle = '#d9d2c4'; c.lineWidth = Math.max(.8, 1.5 / s); for (const w of D.garden.walls) if (!w.over) path(w.p);
    c.fillStyle = '#fff'; c.beginPath(); c.arc(...D.gate.c, 4.5 / s, 0, 7); c.fill(); if (!estate.own) return; c.lineWidth = 2.5 / s; c.strokeStyle = '#5fe0ff'; c.setLineDash([7 / s, 4 / s]); D.others.forEach(path); c.setLineDash([]); c.strokeStyle = '#ffc400'; c.lineWidth = 3.5 / s; D.house.forEach(path);
  },
};
