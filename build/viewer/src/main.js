// Coollattin House explorer. Plan frame: x east along the south front, y north, z up (metres) -> three (x, z, -y).
import { driveGLSL, gravelGLSL } from './gravel.js';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { buildPlants } from './plants.js';
import { makeWorld, BODY, DIRS } from './physics.js';
import { merge, moveLeaf } from './merge.js';
import { redMarks } from './unsure.js';
import { makeMap } from './map.js';
import { photos } from './photos.js';
import { estate } from './estate.js';
const $ = id => document.getElementById(id), V = (x, y, z) => new THREE.Vector3(x, y, z), P = (x, y, z) => V(x, z, -y), clamp = THREE.MathUtils.clamp;
const Q = new URLSearchParams(location.search), A = 'assets/';
const store = { get: (k, d) => { try { return JSON.parse(localStorage.getItem('clt.' + k)) ?? d; } catch { return d; } }, set: (k, v) => { try { localStorage.setItem('clt.' + k, JSON.stringify(v)); } catch { /* private mode */ } } };

// Out of doors the shadows follow you about: thin them out towards the rim of their square, or whole tree shadows pop in and out there. Indoors they
// stay whole to the rim, or the sun would leak in through far walls; light() marks out of doors by an intensity a hair under 1.
THREE.ShaderChunk.shadowmap_pars_fragment = THREE.ShaderChunk.shadowmap_pars_fragment.replace('return mix( 1.0, shadow, shadowIntensity );', 'vec2 rim=abs(shadowCoord.xy-.5)*2.; return mix(1.,shadow,shadowIntensity<1.?shadowIntensity*(1.-smoothstep(.8,1.,max(rim.x,rim.y))):1.);');
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', preserveDrawingBuffer: Q.has('test') });
renderer.domElement.addEventListener('webglcontextlost', () => { // the graphics chip ran out of memory or was reset
  const b = document.createElement('button'); b.textContent = 'The graphics chip stopped the 3D view. Close other heavy programs, then click here to reload.'; b.style.cssText = 'position:fixed;inset:40% 20% auto;z-index:99;padding:20px;font-size:16px'; b.onclick = () => location.reload(); document.exitPointerLock?.(); document.body.append(b);
});
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.localClippingEnabled = true; document.body.prepend(renderer.domElement); const cv = renderer.domElement;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(62, 1, .06, 9000); cam.rotation.order = 'YXZ'; scene.fog = new THREE.FogExp2(0xb9c8d6, .00016);
// where two parts of the house share one plane they flickered through one another; the later in this list now always lies on top (a few steps of the depth buffer, no cost)
const LAYERS = [/^(rubble|cement|y?ashlar)/, /^(plaster|ceiling|render|limewash)/, /^(j[weqp]_|boards)/, /^(stone[gd]|lead|kerb|cobble|slate)/, /^(flags|jb_|jcp_)/, /^(stone|limestone|j_slab|sh_ochre)/, /^(j_pal$|sh_)/, /^(j_|white|paint)/];
const sun = new THREE.DirectionalLight(0xfff0dc, 3.6); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.bias = -.00025; sun.shadow.normalBias = .035; scene.add(sun, sun.target);
const torch = new THREE.PointLight(0xffe2b8, 0, 14, 1.6); scene.add(torch);
const wind = { value: 0 }, clip = new THREE.Plane(V(0, -1, 0), 1e4), clips = [clip];

let L, R, house, plants, red, pics, mode = 'orbit', yaw = 0, pitch = 0, fov = clamp(+store.get('fov', 62) || 62, 45, 80), started = false, sunDir = V(-.35, .7, .75).normalize(), sunK = 1, expUser = 0, amb = 1, cmp = null, room = null, cutLvl = 0, footPx, layersChanged = false;
const keys = {}, groups = {}, bounds = [-6000, -6000, 6000, 6000], EYE = BODY.eye, DOWN = V(0, -1, 0), UP = V(0, 1, 0), orbit = new OrbitControls(cam, cv); orbit.enableDamping = true; orbit.maxPolarAngle = 1.52; orbit.maxDistance = 900; orbit.minDistance = 2;

// ---------- terrain ----------
const grid = (g, x, y) => { const u = clamp((x - g.x0) / g.step, 0, g.n[0] - 1.001), v = clamp((y - g.y0) / g.step, 0, g.n[1] - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, z = g.z, n = g.n[0]; return (z[j * n + i] * (1 - a) + z[j * n + i + 1] * a) * (1 - b) + (z[(j + 1) * n + i] * (1 - a) + z[(j + 1) * n + i + 1] * a) * b; };
const inInner = (x, y) => { const g = L.inner; return x > g.x0 && y > g.y0 && x < g.x0 + g.n[0] - 1 && y < g.y0 + g.n[1] - 1; };
const inDetail = (x, y) => { const g=L.detail; return !!g && x>=g.x0 && y>=g.y0 && x<=g.x0+(g.n[0]-1)*g.step && y<=g.y0+(g.n[1]-1)*g.step; };
const groundZ = (x, y) => inDetail(x, y) ? grid(L.detail, x, y) : inInner(x, y) ? grid(L.inner, x, y) : x > L.cover[0] && x < L.cover[2] && y > L.cover[1] && y < L.cover[3] ? estate.bed(x, y, grid(L.outer, x, y)) : grid(L.far, x, y);
const inFoot = (x, y) => { const g = L.inner, w = g.n[0] - 1; if (!inInner(x, y)) return false; return footPx.data[4 * ((Math.min(1023, (1 - (y - g.y0) / w) * 1024) | 0) * 1024 + ((x - g.x0) / w * 1024 | 0))] > 127; };
// Inside a room's outline and height, or in the doorway between two of them. Lets a room lie under the lawn.
const inRoom = (x, y, z) => { const at = (a, b) => R.rooms.some(r => z > r.z0 - .1 && z < r.z1 && inPoly(r.poly, a, b)); return at(x, y) || [[.6, 0], [0, .6], [.42, .42], [.42, -.42]].some(([a, b]) => at(x + a, y + b) && at(x - a, y - b)); };
const W = makeWorld({ groundZ, inFoot, inRoom, bounds, indoors: (x, y, z) => [[0, 0], [.6, 0], [-.6, 0], [0, .6], [0, -.6], [1.2, 0], [-1.2, 0], [0, 1.2], [0, -1.2]].some(([a, b]) => roomAt(x + a, y + b, z + .3)) });
function gridGeo(g, skip, dz) {
  const [nx, ny] = g.n, p = new Float32Array(nx * ny * 3), I = [];
  for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) { const x = g.x0 + i * g.step, y = g.y0 + j * g.step; p.set([x, g.z[j * nx + i] + (dz ? dz(x, y) : 0), -y], 3 * (j * nx + i)); }
  for (let j = 0; j < ny - 1; j++) for (let i = 0; i < nx - 1; i++) { if (skip && skip(g.x0 + i * g.step, g.y0 + j * g.step)) continue; const a = j * nx + i; I.push(a, a + 1, a + nx + 1, a, a + nx + 1, a + nx); }
  const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.BufferAttribute(p, 3)); o.setIndex(I); o.computeVertexNormals(); return o;
}
async function terrain(tex) {
  const T = async (f, srgb = 1, rep = 1) => { const t = await tex.loadAsync(A + f); if (srgb) t.colorSpace = THREE.SRGBColorSpace; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
  const [g, m1, m2, ft, gd, gn, sd, sn, fd, cd, cn, dm, vd, vn] = await Promise.all([T('ground.jpg', 1, 0), T('mask.png', 0, 0), T('mask2.png', 0, 0), T('foot.png', 0, 0), T('leafy_grass_diff.jpg'), T('leafy_grass_nor_gl.jpg', 0), T('sandy_gravel_diff.jpg'), T('sandy_gravel_nor_gl.jpg', 0), T('forest_leaves_02_diff.jpg'), T('cobblestone_floor_08_diff.jpg'), T('cobblestone_floor_08_nor_gl.jpg', 0), T('drive.png', 0, 0), T('gravel_floor_02_diff.jpg'), T('gravel_floor_02_nor_gl.jpg', 0)]);
  const c = document.createElement('canvas'); c.width = c.height = 1024; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(ft.image, 0, 0, 1024, 1024); footPx = x.getImageData(0, 0, 1024, 1024);
  dm.generateMipmaps = false; dm.minFilter = THREE.LinearFilter; const U = { gT: g, m1, m2, ft, gd, gn, sd, fd, cd, cn, dm, vd, vn }, I = L.inner, C = L.cover, w = I.n[0] - 1, m = new THREE.MeshStandardMaterial({ roughness: 1 });
  m.onBeforeCompile = s => {
    for (const k in U) s.uniforms[k] = { value: U[k] };
    s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position;');
    s.fragmentShader = `varying vec3 vW; uniform sampler2D ${Object.keys(U).filter(k => !/^(dm|vd|vn)$/.test(k)).join(',')}; vec3 dN; float dR;\n${driveGLSL(L.drive)}${gravelGLSL}
      vec3 det(sampler2D t,vec2 p){ return texture2D(t,p).rgb/max(textureLod(t,p,10.).rgb,vec3(.02)); }\n` + s.fragmentShader
      .replace('#include <map_fragment>', `vec2 pl=vec2(vW.x,-vW.z), fu=(pl-vec2(${I.x0.toFixed(1)},${I.y0.toFixed(1)}))/${w.toFixed(1)};
        if(fu.x>0.&&fu.y>0.&&fu.x<1.&&fu.y<1.&&texture2D(ft,fu).r>.5) discard;
        vec2 cu=(pl-vec2(${C[0].toFixed(1)},${C[1].toFixed(1)}))/vec2(${(C[2] - C[0]).toFixed(1)},${(C[3] - C[1]).toFixed(1)});
        vec3 a=texture2D(m1,cu).rgb,b=texture2D(m2,cu).rgb; vec4 dv=drv(pl); vec2 cs=vec2(${(C[2] - C[0]).toFixed(1)},${(C[3] - C[1]).toFixed(1)}), co=vec2(${C[0].toFixed(1)},${C[1].toFixed(1)});
        bool by=dv.w>.5&&abs(dv.x)<1.4; vec2 pa=by?drvAway(pl,dv.x,1.4):pl; vec3 base=textureLod(gT,(pa-co)/cs,by?0.:log2(max(length(fwidth(cu))*4916.,1.))).rgb;
        float lk=gEdge(pl,dv.z); if(dv.w>.5&&dv.x>0.&&abs(dv.z)<1.4){ vec2 cd=drvDir(pl,vec3(0.,0.,1.)); base=mix(textureLod(gT,(pa-cd*(1.4+dv.z)-co)/cs,0.).rgb,textureLod(gT,(pa+cd*(1.4-dv.z)-co)/cs,0.).rgb,lk); } /* lane and court gravel meet at a line */
        float ge=dv.w>.5?gEdge(pl,dv.x):smoothstep(.34,.46,a.r+(gN(pl*2.3)-.5)*.16); ge*=1.-a.b; a.r=ge; float fd_=1.-smoothstep(30.,140.,distance(cameraPosition,vW));
        vec3 gr=mix(det(gd,pl*.45),det(gd,pl*.083+.3),.45),sa=det(sd,pl*.5)*.6+det(sd,pl*.11)*.4;
        vec3 d=mix(gr,vec3(1.),b.r*.5); d=mix(d,mix(det(fd,pl*.4),det(fd,pl*.09),.4),a.g); d=mix(d,sa,b.g); d=mix(d,det(cd,pl*.42),a.b); d=mix(d,vec3(1.),b.b);
        diffuseColor.rgb=base*mix(vec3(1.),d,.85); vec3 gn_=vec3(0.);
        if(ge>0.){ vec3 gc=gravel(pl,base,vec3(.10,.135,.022),dv.w>.5?dv.x:2.,dv.y,dv.w>.5?lk:0.,sd,gd,gn_); diffuseColor.rgb=mix(diffuseColor.rgb,gc,ge); }
        float k=1.-max(a.r,a.b); dN=(texture2D(gn,pl*.45).xyz*2.-1.)*k*(1.-b.r*.55)*.7+vec3(gn_.xy,0.)*a.r*.9+(texture2D(cn,pl*.42).xyz*2.-1.)*a.b; dN*=fd_*(1.-b.b); dR=mix(1.,.08,b.b);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=dR;').replace('#include <normal_fragment_maps>', 'normal=normalize(normal+(viewMatrix*vec4(dN.x,0.,-dN.y,0.)).xyz);');
  };
  const add = (n, geo, mat) => { const o = new THREE.Mesh(geo, mat); o.name = n; o.receiveShadow = true; o.renderOrder = /^Terrain/.test(n) ? 2 : 0; scene.add(o); return o; }; // the ground is drawn after the house, so rooms do not pay for it
  const D = L.detail;
  add('TerrainInner', gridGeo(I, D ? (x, y) => x >= D.x0 && y >= D.y0 && x < D.x0 + (D.n[0]-1)*D.step && y < D.y0 + (D.n[1]-1)*D.step : undefined), m);
  if (D) add('TerrainDetail', gridGeo(D), m); add('TerrainOuter', gridGeo(L.outer, (x, y) => x >= I.x0 && y >= I.y0 && x < I.x0 + w && y < I.y0 + w, estate.sink), m);
  const fm = new THREE.MeshStandardMaterial({ roughness: 1 }); // hills beyond the estate: invented field pattern, real heights
  fm.onBeforeCompile = s => {
    s.vertexShader = 'varying vec3 vW;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position;');
    s.fragmentShader = `varying vec3 vW; vec2 h2(vec2 p){return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5);}
      float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i).x,h2(i+vec2(1,0)).x,f.x),mix(h2(i+vec2(0,1)).x,h2(i+1.).x,f.x),f.y);}\n` + s.fragmentShader.replace('#include <map_fragment>', `
      vec2 p=vW.xz/vec2(210.,170.),n=floor(p),f=fract(p);float a=9.,b=9.;vec2 id;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec2 g=vec2(i,j),o=h2(n+g);float d=length(g+o*.75-f);if(d<a){b=a;a=d;id=n+g;}else if(d<b)b=d;}
      float v=h2(id+7.).x,wd=smoothstep(.56,.6,ns(vW.xz/420.)*.7+ns(vW.xz/110.)*.3);vec3 c=mix(vec3(.055,.095,.022),vec3(.14,.17,.05),v);c=mix(c,vec3(.24,.21,.09),step(.88,v));
      c=mix(c,vec3(.02,.035,.012),1.-smoothstep(.02,.06,b-a));c=mix(c,vec3(.018,.035,.014)*(.7+.6*ns(vW.xz/9.)),wd);diffuseColor.rgb=c;`);
  };
  const ins = (x, y) => x > C[0] && x < C[2] && y > C[1] && y < C[3]; add('TerrainFar', gridGeo(L.far, null, (x, y) => ins(x, y) ? (x > C[0] + 100 && x < C[2] - 100 && y > C[1] + 100 && y < C[3] - 100 ? -18 : -2) : 0), fm);
  // estate walls, buildings and flags
  const [st, stn] = await Promise.all([T('stone_wall_04_diff.jpg'), T('stone_wall_04_nor_gl.jpg', 0)]), sm = new THREE.MeshStandardMaterial({ map: st, normalMap: stn, roughness: 1 }), boxes = [], caps = [];
  const wallBox = (a, b, z0, z1, t, out) => { const l = Math.hypot(b[0] - a[0], b[1] - a[1]), g = new THREE.BoxGeometry(l, z1 - z0, t), u = g.attributes.uv, p = g.attributes.position; for (let i = 0; i < u.count; i++) u.setXY(i, (Math.abs(g.attributes.normal.getX(i)) > .5 ? p.getZ(i) : p.getX(i)) / 2.4, (p.getY(i) + p.getZ(i) * (g.attributes.normal.getY(i) ? 1 : 0)) / 2.4); g.rotateY(Math.atan2(b[1] - a[1], b[0] - a[0])); g.translate((a[0] + b[0]) / 2, (z0 + z1) / 2, -(a[1] + b[1]) / 2); out.push(g); };
  for (const w of L.walls) for (let i = 0; i + 1 < w.length; i++) { const a = w[i], b = w[i + 1], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 6)), q = t => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; for (let j = 0; j < n; j++) { const c = q(j / n), d = q((j + 1) / n), z = groundZ((c[0] + d[0]) / 2, (c[1] + d[1]) / 2); wallBox(c, d, z - 1.2, z + 3.4, .55, boxes); wallBox(c, d, z + 3.4, z + 3.52, .72, caps); } }
  const wh = [], rf = []; for (const b of L.buildings || []) { const n = b.length - 1; if (n < 3) continue; let cx = 0, cy = 0; for (let i = 0; i < n; i++) { cx += b[i][0] / n; cy += b[i][1] / n; } const z = groundZ(cx, cy), pos = []; for (let i = 0; i < n; i++) { const a = b[i], d = b[i + 1]; wallBox(a, d, z - 1.5, z + 3.4, .3, wh); const k = .22, hz = 2.3, e = [cx + (a[0] - cx) * k, cy + (a[1] - cy) * k], f = [cx + (d[0] - cx) * k, cy + (d[1] - cy) * k]; for (const t of [[a, d, f], [a, f, e], [e, f, [cx, cy]]]) for (const v of t) pos.push(v[0], z + (v === a || v === d ? 3.4 : 3.4 + hz), -v[1]); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals(); rf.push(g); }
  const solid = (n, list, mat) => { if (!list.length) return; const o = add(n, mergeGeometries(list), mat); o.castShadow = true; if (!/Pins|Flags/.test(n)) { const g = new THREE.BufferGeometry(); g.setAttribute('position', o.geometry.attributes.position.clone()); g.setIndex(o.geometry.index ? [...o.geometry.index.array] : [...Array(o.geometry.attributes.position.count).keys()]); W.add(g); } return o; };
  solid('GardenWalls', boxes, sm); solid('GardenCoping', caps, new THREE.MeshStandardMaterial({ color: 0x8f8a7d, roughness: 1 })); solid('EstateBuildings', wh, new THREE.MeshStandardMaterial({ color: 0xd8d3c6, roughness: .95 })); solid('EstateRoofs', rf, new THREE.MeshStandardMaterial({ color: 0x4b5058, roughness: .8, side: THREE.DoubleSide }));
  const pole = [], fl = []; for (const [x, y] of L.pins) { const z = groundZ(x, y), a = new THREE.CylinderGeometry(.015, .015, 2.2, 6), f = new THREE.PlaneGeometry(.5, .34); a.translate(x, z + 1.1, -y); f.translate(x + .26, z + 2, -y); pole.push(a); fl.push(f); W.addTrunk(x, -y, z, z + 2.2, .02); } solid('Pins', pole, new THREE.MeshStandardMaterial({ color: 0xf4f1e6 })); solid('Flags', fl, new THREE.MeshStandardMaterial({ color: 0xc3271d, side: THREE.DoubleSide }));
  await estate.build({ L, scene, add, W, groundZ, wind, tex: U, ground: m, stone: sm, wallBox });
}
function grassBlades() { // blades wrap round the camera; height and cover are read from textures
  const DG = L.detail || L.inner;
  const detailHeightTexture = new THREE.DataTexture(new Float32Array(DG.z), DG.n[0], DG.n[1], THREE.RedFormat, THREE.FloatType);
  detailHeightTexture.minFilter = detailHeightTexture.magFilter = THREE.NearestFilter; detailHeightTexture.needsUpdate = true;
  const g = L.inner, n = g.n[0], h = new THREE.DataTexture(new Float32Array(g.z), n, n, THREE.RedFormat, THREE.FloatType); h.minFilter = h.magFilter = THREE.NearestFilter; h.needsUpdate = true;
  const N = 46000, b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.Float32BufferAttribute([-.013, 0, 0, .013, 0, 0, .008, .55, 0, -.008, .55, 0, 0, 1, 0], 3)); b.setAttribute('normal', new THREE.Float32BufferAttribute(Array(5).fill([0, 1, 0]).flat(), 3)); b.setIndex([0, 1, 2, 0, 2, 3, 3, 2, 4]);
  const ig = new THREE.InstancedBufferGeometry().copy(b), r = new Float32Array(N * 4); for (let i = 0; i < r.length; i++) r[i] = Math.random(); ig.setAttribute('rn', new THREE.InstancedBufferAttribute(r, 4)); ig.instanceCount = N;
  const cam2 = { value: V(0, 0, 0) }, tx = new THREE.TextureLoader(), m1 = tx.load(A + 'mask.png'), m2 = tx.load(A + 'mask2.png'), ft = tx.load(A + 'foot.png'), dm = tx.load(A + 'drive.png'), gT = tx.load(A + 'ground.jpg'); dm.generateMipmaps = false; dm.minFilter = THREE.LinearFilter; gT.colorSpace = THREE.SRGBColorSpace; const C = L.cover;
  const m = new THREE.MeshStandardMaterial({ side: THREE.DoubleSide, roughness: .8 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { hT: { value: h }, dT: { value: detailHeightTexture }, m1: { value: m1 }, m2: { value: m2 }, ft: { value: ft }, gT: { value: gT }, dm: { value: dm }, cp: cam2, uT: wind });
    s.vertexShader = 'attribute vec4 rn; uniform sampler2D hT,dT,m1,m2,ft,gT; uniform vec3 cp; uniform float uT; varying vec3 gc;\n' + driveGLSL(L.drive) + s.vertexShader.replace('#include <begin_vertex>', `
      const float S=22.; vec2 c=vec2(cp.x,-cp.z), q=c+mod(rn.xy*S-c,S)-S*.5, o=vec2(${g.x0.toFixed(1)},${g.y0.toFixed(1)}), u=q-o; float W=${(n - 1).toFixed(1)}; ivec2 i0=ivec2(clamp(u,vec2(0.),vec2(W-1.))); vec2 fr=clamp(u-vec2(i0),0.,1.);
      float z=mix(mix(texelFetch(hT,i0,0).r,texelFetch(hT,i0+ivec2(1,0),0).r,fr.x),mix(texelFetch(hT,i0+ivec2(0,1),0).r,texelFetch(hT,i0+ivec2(1,1),0).r,fr.x),fr.y);
       { vec2 du=(q-vec2(${DG.x0.toFixed(1)},${DG.y0.toFixed(1)}))/${DG.step.toFixed(3)};
         vec2 dn=vec2(${(DG.n[0]-1).toFixed(1)},${(DG.n[1]-1).toFixed(1)});
         if(du.x>=0. && du.y>=0. && du.x<=dn.x && du.y<=dn.y){
           ivec2 di=ivec2(min(floor(du),dn-1.)); vec2 df=du-vec2(di);
           z=mix(mix(texelFetch(dT,di,0).r,texelFetch(dT,di+ivec2(1,0),0).r,df.x),mix(texelFetch(dT,di+ivec2(0,1),0).r,texelFetch(dT,di+ivec2(1,1),0).r,df.x),df.y);
         }
       }
      vec2 cu=(q-vec2(${C[0].toFixed(1)},${C[1].toFixed(1)}))/vec2(${(C[2] - C[0]).toFixed(1)},${(C[3] - C[1]).toFixed(1)}); vec3 a=texture2D(m1,cu).rgb,b=texture2D(m2,cu).rgb; vec4 dv=drv(q); if(dv.w>.5) a.r=step(-.03,dv.x); /* no blades on a road */ float on=step(0.,u.x)*step(0.,u.y)*step(u.x,W)*step(u.y,W)*(1.-step(.5,texture2D(ft,u/W).r))*step(max(max(a.r,a.b),max(b.g,b.b)),.35)*step(rn.w,1.-a.g*.9);
      float H=mix(.13,.045,b.r)*(.5+rn.z)*on*(1.-smoothstep(S*.33,S*.5,distance(q,c))); float an=rn.w*6.283; vec3 transformed=vec3(position.x*cos(an)*step(.001,H),position.y*H,position.x*sin(an)*step(.001,H)); float bd=position.y*position.y*H; transformed.xz+=vec2(cos(an*3.),sin(an*3.))*bd*.6+vec2(sin(uT*1.7+q.x*.7),cos(uT*1.3+q.y*.6))*bd*.12; transformed+=vec3(q.x,z,-q.y);
      vec2 pa=dv.w>.5&&dv.x<0.&&dv.x>-1.4?drvAway(q,dv.x,1.4):q; gc=texture2D(gT,(pa-vec2(${C[0].toFixed(1)},${C[1].toFixed(1)}))/vec2(${(C[2] - C[0]).toFixed(1)},${(C[3] - C[1]).toFixed(1)})).rgb*(.75+.65*position.y)*(.85+.3*rn.z);`);
    s.fragmentShader = 'varying vec3 gc;\n' + s.fragmentShader.replace('#include <map_fragment>', 'diffuseColor.rgb=gc;').replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal=normalize((viewMatrix*vec4(0.,1.,0.,0.)).xyz);');
  };
  const o = new THREE.Mesh(ig, m); o.name = 'Grass'; o.frustumCulled = false; o.renderOrder = 3; o.receiveShadow = true; scene.add(o); o.userData.cp = cam2.value; return o;
}

// ---------- house ----------
const uFloor = { value: .014 }, uDark = { value: 1 }, uSky = { value: new THREE.Color(2.9, 2.75, 2.5) };
function litMaterial(m) { // COLOR_0 holds sqrt(baked sky visibility + bounce): scale ambient light with it, never the paint colour
  const c = m.clone(); c.vertexColors = true; if (c.map) c.map.anisotropy = 4; c.clippingPlanes = clips; c.clipShadows = true; c.side = THREE.DoubleSide; c.shadowSide = THREE.DoubleSide; { const t = { boards: [2.1, 2.1, 2.1], lead: [.8, .8, .8], ashlar: [1.28, 1.29, 1.3], rubble: [1.5, 1.52, 1.55], rubbleg: [1.5, 1.52, 1.55] }[m.name]; if (t) { c.color.r *= t[0]; c.color.g *= t[1]; c.color.b *= t[2]; } } // tuned against the photographs
  if (/glass/i.test(m.name)) { Object.assign(c, { color: new THREE.Color(0x1b2322), roughness: .03, metalness: 0, transparent: true, opacity: .3, transmission: 0, envMapIntensity: 1.5, depthWrite: false, vertexColors: false }); c.name = m.name;
    c.onBeforeCompile = s => { s.uniforms.uDark = uDark; s.fragmentShader = 'uniform float uDark;\n' + s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.a=mix(diffuseColor.a,.94,uDark*smoothstep(10.,32.,length(vViewPosition)));'); }; return c; } // by day a window seen from afar is a dark pane, not a view of the wallpaper
  c.onBeforeCompile = s => {
    s.uniforms.uFloor = uFloor; s.uniforms.uSky = uSky; 
    s.fragmentShader = 'uniform float uFloor; uniform vec3 uSky;\n' + s.fragmentShader.replace('#include <color_fragment>', '').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
      vec3 av=vColor.rgb*vColor.rgb; av+=uFloor*(1.-av); reflectedLight.indirectDiffuse=mix(uSky*BRDF_Lambert(material.diffuseColor),reflectedLight.indirectDiffuse*1.25,smoothstep(.12,.5,av.g))*av; reflectedLight.indirectSpecular*=av;`);
  }; c.customProgramCacheKey = () => 'lit'; return c;
}
const shown = o => { for (; o && o !== scene; o = o.parent) if (!o.visible) return false; return true; }, pause = () => new Promise(r => setTimeout(r));
// Names the model may use: a node called Door... is a leaf, drawn shut, hinged at its local -X edge (extras.swing = 1 or -1 forces a side).
// "_inside" in a name: indoor ornament, not drawn from more than 25 m away (unless the building is opened up).
// "nocollide" in a node's or an ancestor's name: drawn, never solid. "_col": solid, never drawn (a simple stand-in for ornament).
async function loadHouse(onP) {
  const ld = new GLTFLoader(); ld.setMeshoptDecoder(MeshoptDecoder); const g = await ld.loadAsync(A + 'house.glb', e => onP(e.total ? e.loaded / e.total : 0)); house = g.scene; scene.add(house); house.updateMatrixWorld(true);
  const parts = [], solid = new Map(), dl = new Map(), mats = new Map(), v = V(), old = [];
  house.traverse(o => { if (/^(MainHouse|EastWing|WestWing|MiddleYard|OuterYard)_(L\d(_CeilingSlab|_Ceiling_nocollide)?|Roof|Portico)$/.test(o.name) || o.name === 'SiteWalls') groups[o.name] = o; });
  for (const n in groups) { const o = groups[n]; if (!o.isMesh) continue; const h = groups[n] = new THREE.Group(); h.name = n; o.parent.add(h); h.updateMatrixWorld(true); h.attach(o); } // a layer of one material loads as a bare mesh: give it a holder, as the loose meshes are thrown away below
  house.traverse(o => {
    if (!o.isMesh) return; let layer = null, door = null, light, col = true, draw = true, inside = false;
    for (let p = o; p && p !== house; p = p.parent) { const n = p.name; light ??= p.userData.amb; if (/^Door(?!s)/.test(n)) door = p; if (/nocollide/i.test(n)) col = false; if (/_col(?![a-z])/i.test(n)) draw = false; if (/_inside/i.test(n)) inside = true; if (!layer && groups[n] === p) layer = p; } layer ||= house; old.push(o);
    if (door && !dl.has(door)) { const X = V().setFromMatrixColumn(door.matrixWorld, 0).setY(0).normalize(); dl.set(door, { node: door, ux: X.x, uz: X.z, lo: 1e9, hi: -1e9, n0: 1e9, n1: -1e9, y0: 1e9, y1: -1e9, swing: Math.sign(door.userData.swing || 0), on: () => shown(layer) && shown(door) }); }
    const l = door && dl.get(door), ps = o.geometry.attributes.position, c = o.geometry.attributes.color;
    if (draw) parts.push({ mesh: o, layer, light: light ?? .4, door: l, ghost: !col, inside });
    if (l) { for (let i = 0; i < ps.count; i++) { v.fromBufferAttribute(ps, i).applyMatrix4(o.matrixWorld); l.y0 = Math.min(l.y0, v.y); l.y1 = Math.max(l.y1, v.y); const u = v.x * l.ux + v.z * l.uz, n = v.z * l.ux - v.x * l.uz; l.lo = Math.min(l.lo, u); l.hi = Math.max(l.hi, u); l.n0 = Math.min(l.n0, n); l.n1 = Math.max(l.n1, n); } return; }
    if (!col) return; const pa = new Float32Array(ps.count * 3), ca = new Float32Array(ps.count); for (let i = 0; i < ps.count; i++) { v.fromBufferAttribute(ps, i).applyMatrix4(o.matrixWorld).toArray(pa, i * 3); ca[i] = c ? c.getY(i) ** 2 : .3; }
    const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(pa, 3)); q.setAttribute('a', new THREE.BufferAttribute(ca, 1)); q.setIndex(o.geometry.index ? Array.from(o.geometry.index.array) : [...Array(ps.count).keys()]); if (!solid.has(layer)) solid.set(layer, []); solid.get(layer).push(q);
  });
  for (const [layer, gs] of solid) { W.add(mergeGeometries(gs), () => shown(layer), true); await pause(); }
  // the hinge is the leaf's local -X edge. It is measured from the geometry because gltf-transform's quantising moves every node's origin to the middle of its mesh
  for (const l of dl.values()) { const n = (l.n0 + l.n1) / 2; l.x = l.lo * l.ux - n * l.uz; l.z = l.lo * l.uz + n * l.ux; l.w = l.hi - l.lo; W.addDoor(l); const m = new THREE.Matrix4(), t = new THREE.Matrix4(); l.move = a => moveLeaf(l, m.makeTranslation(l.x, 0, l.z).multiply(t.makeRotationY(a)).multiply(t.makeTranslation(-l.x, 0, -l.z))); }
  loadHouse.stats = merge(parts, m => { if (!mats.has(m)) { const t = litMaterial(m), k = LAYERS.findIndex(r => r.test(m.name)); if (k > 0) { t.polygonOffset = true; t.polygonOffsetUnits = -k; } mats.set(m, t); } return mats.get(m); });
  for (const o of old) { o.removeFromParent(); o.geometry.dispose(); }
}

// ---------- moving about ----------
const dirv = () => V(0, 0, -1).applyEuler(cam.rotation), down = (...k) => k.some(c => keys[c]) ? 1 : 0;
function wish() { // wished velocity, m/s
  const w = mode === 'walk', f = down('KeyW', 'ArrowUp') - down('KeyS', 'ArrowDown') + pad.y, r = down('KeyD', 'ArrowRight') - down('KeyA', 'ArrowLeft') + pad.x, u = w ? 0 : down('KeyE', 'Space') - down('KeyQ'), fast = down('ShiftLeft', 'ShiftRight'), m = V(0, 0, 0);
  m.addScaledVector(w ? V(-Math.sin(yaw), 0, -Math.cos(yaw)) : dirv(), f).addScaledVector(V(Math.cos(yaw), 0, -Math.sin(yaw)), r); m.y += u; m.clampLength(0, 1); return m.multiplyScalar(w ? (fast ? room ? 4.6 : 6.5 : 2.4) : room ? (fast ? 6 : 2.8) : fast ? 55 : 13);
}
const pad = { x: 0, y: 0 }; let shadowDirty = true, shadowAge = 9; const lastS = V(1e9, 0, 0);
function sim(dt) { if (mode === 'orbit') { orbitStep(); W.moveDoors(cam.position, dt, false); return; } cam.rotation.set(pitch, yaw, 0); const w = wish(); mode === 'walk' ? W.walk(cam.position, w, dt) : W.fly(cam.position, w, dt); if (W.moveDoors(cam.position, dt, mode === 'walk' || w.length() < 7)) shadowDirty ||= shadowAge > .12; }
// Orbit: OrbitControls proposes a pose, then the camera travels there along the arc and stops at the first thing in the way.
const oP = V(), oT = V(), SKY = [P(68, -46, 46), P(-20, 28, 3)];
const orbitOk = p => p.y > (inFoot(p.x, -p.z) ? -1e3 : groundZ(p.x, -p.z)) + 1 && W.clear(p, false, .6) && !W.cast(p, UP, 80); // open sky above means not inside anything
function orbitHome() { cam.position.copy(SKY[0]); orbit.target.copy(SKY[1]); cam.lookAt(orbit.target); oP.copy(cam.position); oT.copy(orbit.target); }
function orbitStep() {
  orbit.update(); if (layersChanged) { layersChanged = false; if (!orbitOk(oP)) return orbitHome(); } const p = cam.position, d = p.distanceTo(oP); if (d < 1e-5) return;
  const a = new THREE.Spherical().setFromVector3(oP.clone().sub(oT)), b = new THREE.Spherical().setFromVector3(p.clone().sub(orbit.target)); let dt = b.theta - a.theta; dt -= Math.round(dt / (2 * Math.PI)) * 2 * Math.PI;
  const n = clamp(Math.ceil(Math.max(d, Math.abs(dt) * Math.max(a.radius, b.radius)) / .5), 1, 3000), q = V(), last = oP.clone(), T = V(), goal = orbit.target.clone(); let k = 0;
  for (let i = 1; i <= n; i++) { const t = i / n; T.lerpVectors(oT, goal, t); q.setFromSpherical(new THREE.Spherical(a.radius + (b.radius - a.radius) * t, a.phi + (b.phi - a.phi) * t, a.theta + dt * t)).add(T); if (!orbitOk(q) || W.cast(last, q.clone().sub(last).normalize(), last.distanceTo(q))) break; last.copy(q); k = t; }
  if (k < 1) { p.copy(last); orbit.target.lerpVectors(oT, goal, k); cam.lookAt(orbit.target); } oP.copy(p); oT.copy(orbit.target);
}

// ---------- light ----------
let hdr, pm, envPhoto, skyMode = 'photo', skyMesh, skyEnv;
async function photoSky() {
  hdr = await new HDRLoader().setDataType(THREE.FloatType).loadAsync(A + 'sky.hdr'); const { data: d, width: w, height: h } = hdr.image; let b = 0, bi = 0; for (let i = 0; i < w * h; i++) if (d[i * 4 + 1] > b) { b = d[i * 4 + 1]; bi = i; }
  const want = Math.round((Math.atan2(sunDir.z, sunDir.x) / (2 * Math.PI) + .5) * w), sh = want - bi % w, el = (.5 - ((bi / w | 0) + .5) / h) * Math.PI, o = new Float32Array(d.length); // roll the panorama so its sun sits where the light is
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const s = (y * w + x) * 4, t = (y * w + ((x + sh) % w + w) % w) * 4; for (let c = 0; c < 3; c++) o[t + c] = Math.min(24, d[s + c]); o[t + 3] = 1; }
  { let r = 0, g = 0, b2 = 0, n = 0; for (let i = 0; i < w * h / 2; i += 7) { r += o[i * 4]; g += o[i * 4 + 1]; b2 += o[i * 4 + 2]; n++; } const l = (r + g + b2) / 3 / n; for (let i = Math.floor(h * .505) * w; i < w * h; i++) { o[i * 4] = l * .62; o[i * 4 + 1] = l * .6; o[i * 4 + 2] = l * .54; } } // sunlit ground instead of the sky-only panorama's empty half
  hdr.image.data = o; hdr.needsUpdate = true; hdr.mapping = THREE.EquirectangularReflectionMapping; const az = Math.atan2(sunDir.z, sunDir.x); photoSky.dir = V(Math.cos(az) * Math.cos(el), Math.sin(el), Math.sin(az) * Math.cos(el)); pm = new THREE.PMREMGenerator(renderer); envPhoto = pm.fromEquirectangular(hdr).texture;
}
function solar(day, hr) { // NOAA short form; hr is clock time (IST = UTC+1 between late March and late October)
  const [la, lo] = L.latlon, dst = day >= 88 && day <= 298 ? 1 : 0, g = 2 * Math.PI / 365 * (day - 1 + (hr - dst - 12) / 24), eq = 229.18 * (.000075 + .001868 * Math.cos(g) - .032077 * Math.sin(g) - .014615 * Math.cos(2 * g) - .040849 * Math.sin(2 * g)), dc = .006918 - .399912 * Math.cos(g) + .070257 * Math.sin(g) - .006758 * Math.cos(2 * g) + .000907 * Math.sin(2 * g) - .002697 * Math.cos(3 * g) + .00148 * Math.sin(3 * g);
  const H = ((hr - dst) * 60 + eq + 4 * lo) / 4 - 180, h = H * Math.PI / 180, f = la * Math.PI / 180, alt = Math.asin(Math.sin(f) * Math.sin(dc) + Math.cos(f) * Math.cos(dc) * Math.cos(h)), az = Math.atan2(-Math.sin(h) * Math.cos(dc), Math.cos(f) * Math.sin(dc) - Math.sin(f) * Math.cos(dc) * Math.cos(h)); return { alt, az: (az + 2 * Math.PI) % (2 * Math.PI) };
}
function sunVec({ alt, az }) { const e = Math.sin(az), n = Math.cos(az), [s, c] = L.north; return P((e * c + n * s) * Math.cos(alt), (-e * s + n * c) * Math.cos(alt), Math.sin(alt)); }
// How far the eye opens for the height of the sun (degrees): found by trying, so that the house from the air is about as bright as under the photographed sky, and dim but readable at dusk.
const HEIGHT = [[-10, 30], [-4, 30], [0, 20], [2, 10], [6, 3.4], [10, 1.9], [14, 1.3], [18, 1.1], [27, .7], [37, .46], [49, .34], [60, .29]];
let sunE = 1; const moon = new THREE.AmbientLight(0x9fb2d8, 0); scene.add(moon); // a little light after sunset, or the grounds are pitch black
function byHeight(d) { let i = 1; while (i < HEIGHT.length - 1 && HEIGHT[i][0] < d) i++; const [a, p] = HEIGHT[i - 1], [b, q] = HEIGHT[i]; return p * (q / p) ** clamp((d - a) / (b - a), 0, 1); }
function setSky(m) {
  skyMode = m; sunE = 1; moon.intensity = 0; $('sPhoto').classList.toggle('on', m === 'photo'); $('sSun').classList.toggle('on', m === 'sun');
  if (m === 'photo') { sunDir.copy(photoSky.dir); sunK = 1; scene.background = hdr; scene.environment = envPhoto; scene.environmentIntensity = 1.25; uSky.value.setRGB(2.9, 2.75, 2.5); sun.color.set(0xffeeda); if (skyMesh) skyMesh.visible = false; $('sunTxt').textContent = 'Photographed sky, afternoon light on the south front.'; }
  else {
    const day = +$('day').value, hr = +$('hr').value, s = solar(day, hr), deg = s.alt * 57.2958, dt = new Date(2025, 0, day); sunDir.copy(sunVec(s)); sunK = clamp((deg + .5) / 9, 0, 1);
    if (!skyMesh) { skyMesh = new Sky(); skyMesh.scale.setScalar(8000); skyMesh.renderOrder = 4; const u = skyMesh.material.uniforms; u.rayleigh.value = 1.1; u.mieCoefficient.value = .006; u.mieDirectionalG.value = .8; scene.add(skyMesh); }
    skyMesh.visible = true; scene.background = null; skyMesh.material.uniforms.sunPosition.value.copy(sunDir); const t = new THREE.Scene(), k = skyMesh.clone(); k.scale.setScalar(100); k.position.set(0, 0, 0); /* it follows the camera, and the light must not depend on where you stand */ t.add(k); const old = skyEnv, disc = skyMesh.material.uniforms.showSunDisc; disc.value = 0; skyEnv = pm.fromScene(t, 0, .1, 1000); disc.value = 1; /* the lamp is the sun already */ sunE = byHeight(deg); moon.intensity = .03 * clamp(1 - deg / 3, 0, 1); scene.environment = skyEnv.texture; old?.dispose(); scene.environmentIntensity = .75 * clamp((deg + 8) / 20, .02, 1); uSky.value.setRGB(3, 2.8, 2.55).multiplyScalar(scene.environmentIntensity); sun.color.setHSL(.09, clamp(1.1 - deg / 40, .15, .9), clamp(.6 + deg / 100, .6, .93));
    $('sunTxt').textContent = `${dt.toLocaleDateString('en-IE', { day: 'numeric', month: 'long' })}, ${String(hr | 0).padStart(2, '0')}:${String(Math.round(hr % 1 * 60) % 60).padStart(2, '0')}. Sun ${deg > 0 ? deg.toFixed(0) + '° high, bearing ' + (s.az * 57.2958).toFixed(0) + '°' : 'below the horizon: press T for the torch'}.`;
  }
  shadowDirty = true;
}
function light() {
  const hi = clamp(cam.position.y - groundZ(clamp(cam.position.x, -6000, 6000), clamp(-cam.position.z, -6000, 6000)), 0, 300), far = hi > 25 || (cmp && !room), c = far ? V(-30, 0, -30) : cam.position.clone(), S = far ? 125 : room ? 22 : 75;
  if (c.distanceTo(lastS) > 3 || shadowDirty) { sun.shadow.intensity = far || room ? 1 : .999; shadowAge = 0; lastS.copy(c); const t = 2 * S / 4096, q = new THREE.Quaternion().setFromUnitVectors(V(0, 0, 1), sunDir), v = c.clone().applyQuaternion(q.clone().invert()); v.x = Math.round(v.x / t) * t; v.y = Math.round(v.y / t) * t; v.applyQuaternion(q); sun.target.position.copy(v); sun.position.copy(v).addScaledVector(sunDir, 260); const k = sun.shadow.camera; Object.assign(k, { left: -S, right: S, top: S, bottom: -S, near: 1, far: 560 }); k.updateProjectionMatrix(); renderer.shadowMap.needsUpdate = true; shadowDirty = false; }
  sun.intensity = 4.1 * sunK * Math.max(0, Math.sign(sunDir.y));
}
let ax = 0; const LOOK = 64, seen = new Float32Array(LOOK).fill(-1);
function adapt(dt) { // the eye adjusting to dark rooms: baked light round the camera, always in the same 64 directions, so that it settles in about a second and then holds still
  if (room) { for (let k = 0; k < 8; k++) { ax = (ax + 1) % LOOK; const a = ax * 2.4, e = Math.sin(ax * 1.7) * .5, h = W.cast(cam.position, V(Math.cos(a) * Math.cos(e), Math.sin(e), Math.sin(a) * Math.cos(e)), 25); seen[ax] = h ? h.geo.attributes.a?.getX(h.a) ?? 1 : -1; } let s = 0, n = 0; for (const v of seen) if (v >= 0) { s += v; n++; } if (n) amb *= (clamp(s / n + uFloor.value, .008, 1) / amb) ** (1 - Math.exp(-4 * dt)); } else { seen.fill(-1); amb **= Math.exp(-4 * dt); }
  renderer.toneMappingExposure = 1.02 * 2 ** expUser * Math.min(sunE > 1 ? 60 : 34, sunE * Math.min(34, amb ** -.86)); // at night a room stays dim
}

// ---------- rooms, plan map ----------
const inPoly = (p, x, y) => { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if (p[i][1] > y !== p[j][1] > y && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; };
const roomAt = (x, y, z) => R.rooms.find(r => z > r.z0 - .4 && z < r.z1 + .25 && inPoly(r.poly, x, y));
const NAMES = { 'MH-L2010': 'Library', 'MH-L2011': 'Drawing Room', 'MH-L2009': 'Dining Room', 'MH-L2-u01': "Lady Juliet's Study", 'MH-ST02': 'Stair hall', 'MH-L2017': 'Billiards Room', 'MH-L2015': 'one room with MH-L2016', 'MH-L2007': 'Dressing Room',
  'MH-L3004': 'Master Bedroom', 'MH-L3015': "Lady Juliet's Bedroom", 'MH-L1008': "Servants' Hall", 'MH-L1-NE': "Butler's Pantry", 'MH-L1010': 'Beer Cellar', 'MH-L1011': 'Coal Cellar', 'MH-L1012': 'Linen Room', 'MH-L1014': 'Wine Cellar', 'MH-L1017': "Housekeeper's Room", 'MH-L1020': 'The Still Room',
  'EW-L1001': 'Main Hall', 'EW-L1002': 'Morning Room', 'EW-L2001': "Lady Fitzwilliam's Room", 'EW-L2005': 'Living Room', 'WW-L1023': 'Main Kitchen', ...Object.fromEntries([18, 19, 20, 21, 23, 24, 25].map(n => ['WW-L20' + n, 'Nursery'])) }, // the tour's own room names (tour_name in survey/rooms_*.json; the ones in small letters there are descriptions, not names). The floor plan's code is always the main label on the maps
  nameOf = r => r.name || NAMES[r.code] || '';
const USES = { '': 'Not set', bed: 'Bedroom', ens: 'Ensuite', bath: 'Bathroom', liv: 'Living / reception', kit: 'Kitchen / pantry', plant: 'Plant room', store: 'Storage / laundry', circ: 'Circulation', other: 'Other' }, UC = { bed: '#6d8fc7', ens: '#5bb5b0', bath: '#3f8f9b', liv: '#d9a24e', kit: '#c96b4a', plant: '#8b63a8', store: '#8d8a7c', circ: '#c9c4b0', other: '#a7b36a' };
let uses = store.get('uses', {}), marks = store.get('marks', []), tintOn = false; const tint = new THREE.Group(), mk = new THREE.Group(), ml = new THREE.Group(); scene.add(tint, mk, ml);
const MK = [['Socket', '#f2c230'], ['Light', '#fff3b0'], ['Switch', '#e58a2b'], ['Radiator', '#d8483a'], ['Water supply', '#3a86d8'], ['Waste / soil', '#7a5136'], ['Vent / extract', '#8ecbd0'], ['Data', '#9b5fd0'], ['Note', '#ffffff']];
if (!uses || typeof uses !== 'object' || Array.isArray(uses)) uses = {}; for (const k in uses) if (!USES[uses[k]] || !uses[k]) delete uses[k];
marks = Array.isArray(marks) ? marks.filter(m => m && MK[m.t] && Array.isArray(m.p) && m.p.length === 3 && m.p.every(Number.isFinite)) : [];
function drawTint() { tint.clear(); if (!tintOn) return; for (const r of R.rooms) { const u = uses[r.code]; const s = new THREE.Shape(r.poly.map(p => new THREE.Vector2(...p))), m = new THREE.Mesh(new THREE.ShapeGeometry(s), new THREE.MeshBasicMaterial({ color: u ? UC[u] : '#777', transparent: true, opacity: u ? .75 : .25, side: THREE.DoubleSide, clippingPlanes: clips, toneMapped: false })); m.rotation.x = -Math.PI / 2; m.position.y = r.z0 + .03; tint.add(m); } }
function drawMarks() { mk.children.forEach(o => { o.geometry.dispose(); o.material.dispose(); }); mk.clear(); marks.forEach((m, i) => { const o = new THREE.Mesh(new THREE.SphereGeometry(.07, 14, 10), new THREE.MeshBasicMaterial({ color: MK[m.t][1], toneMapped: false })); o.position.set(...m.p); o.userData.i = i; mk.add(o); }); mk.updateMatrixWorld(true); store.set('marks', marks); $('mtxt').textContent = marks.length ? `${marks.length} marker${marks.length > 1 ? 's' : ''} placed.` : ''; }
let mapT = 0, map, gImg;
const WN = { MainHouse: 'Main House', EastWing: 'East Wing', WestWing: 'West Wing', MiddleYard: 'Middle Yard', OuterYard: 'Outer Yard' };
function setRoom(r) {
  if (r === room) return; room = r; shadowDirty = true; const e = $('room'); e.hidden = !r; if (!r) return;
  e.innerHTML = `<b>${nameOf(r) || r.code}</b><br>${nameOf(r) ? r.code + '<br>' : ''}<span style="color:var(--dim)">${/-u\d/.test(r.code) ? 'no number on the plan<br>' : ''}${WN[r.wing]}, level ${r.floor}${uses[r.code] ? ' · ' + USES[uses[r.code]] : ''}</span><table>` + [['Floor area', r.area.toFixed(1) + ' m²'], ['Ceiling height (est.)', r.height.toFixed(2) + ' m'], ['Volume', r.volume.toFixed(0) + ' m³'], ['External wall, net', r.ext_wall_area + ' m²'], ['Windows', r.windows ? `${r.windows} · ${r.window_area} m²` : 'none'], ['Printed on plan', r.printed || '–'], ...(red?.about(r) || [])].map(t => `<tr><td>${t[0]}</td><td>${t[1]}</td></tr>`).join('') + '</table>'; $('use').value = uses[r.code] || '';
}

// ---------- modes and UI ----------
let measured = '';
function help() {
  const lock = document.pointerLockElement === cv, look = lock ? '' : 'Click, or drag, to look · ', esc = lock ? ' · <kbd>Esc</kbd> free the mouse' : '';
  $('help').innerHTML = measured || { walk: `${look}<kbd>W A S D</kbd> walk · <kbd>Shift</kbd> run · <kbd>T</kbd> torch${torch.on ? ' <b>on</b>' : ''} · <kbd>M</kbd> map${esc}`, fly: `${look}<kbd>W A S D</kbd> fly · <kbd>E</kbd> <kbd>Q</kbd> up, down · <kbd>Shift</kbd> fast · <kbd>M</kbd> map${esc}`, orbit: 'Drag to turn · scroll to zoom · right-drag to move · <kbd>M</kbd> map' }[mode];
}
let left = null; // where you were when you pressed Orbit
function setMode(m) {
  if (m === 'orbit' && ruler) $('ruler').click(); if (m === 'orbit' && mode !== 'orbit' && started) left = [cam.position.clone(), cam.getWorldDirection(V())];
  mode = m; for (const [k, v] of [['mWalk', 'walk'], ['mFly', 'fly'], ['mOrbit', 'orbit']]) { $(k).classList.toggle('on', v === m); $(k).setAttribute('aria-pressed', v === m); } orbit.enabled = m === 'orbit'; $('x').style.display = m === 'orbit' ? 'none' : 'block'; W.reset(cam.position, m === 'walk');
  if (m === 'orbit') { document.exitPointerLock?.(); if (cam.position.y < 20 || !orbitOk(cam.position)) orbitHome(); else { orbit.target.copy(SKY[1]); cam.lookAt(SKY[1]); oP.copy(cam.position); oT.copy(orbit.target); } } red?.mode(m); help();
}
function face(d) { pitch = Math.asin(clamp(d.y, -1, 1)); yaw = Math.atan2(-d.x, -d.z); cam.rotation.set(pitch, yaw, 0); }
function look(p, to) { cam.position.copy(p); face(to.clone().sub(p).normalize()); W.reset(cam.position, mode === 'walk'); if (mode !== 'orbit') W.moveDoors(cam.position, 0, true, true); else { orbit.target.copy(to); oP.copy(p); oT.copy(to); } shadowDirty = true; plants?.userData.update(p, true); }
// [name, how, plan position (z only matters indoors), plan point to look at]. Every arrival is moved to the nearest clear standing place.
const SPOTS = [['South front', 'walk', [12, -34, 0], [12, 0, 7]], ['Entrance hall (south)', 'room', [11.9, 1.6, 3.5], [11.5, 12, 5]], ['Stair hall', 'room', [9.95, 14.2, 3.5], [9.6, 8, 6.6]], ['Main room, south-east', 'room', [17, 6.6, 3.5], [22.8, 2.2, 5]], ['North portico', 'walk', [17, 55.5, 0], [20.5, 43, 3]], ['Middle Yard', 'walk', [-28, 60, 0], [-28, 40, 3]], ['Outer Yard', 'walk', [-52, 51, 0], [-90, 51, 2]], ['West lawn', 'walk', [-36, 8, 0], [0, 14, 6]], ['East side', 'walk', [48, 10, 0], [24, 16, 6]], ['Walled garden, gate to the house', 'walk', [-452, 0, 0], [-549, 10, 2]], ['House from the air', 'fly', [68, -46, 46], [-8, 24, 2]], ['Yards from the air', 'fly', [-34, 118, 48], [-34, 40, 0]], ['Golf course from the air', 'fly', [260, -420, 130], [0, 0, 0]]];
function spot(i) { const [, k, p, t] = SPOTS[i]; endCmp(); let v; if (k === 'fly') { setMode('fly'); v = P(...p); } else { const y = k === 'walk' ? groundZ(p[0], p[1]) : p[2]; v = W.stand(p[0], -p[1], y + .8, { reach: 6 }) || P(p[0], p[1], y + EYE); setMode('walk'); } look(v, P(...t)); }
const roomBy = q => { q = String(q).trim().toLowerCase(); return q && (R.rooms.find(r => r.code.toLowerCase() === q) || R.rooms.find(r => nameOf(r).toLowerCase() === q) || R.rooms.find(r => r.code.toLowerCase().endsWith('-' + q)) || (q.length > 2 && R.rooms.find(r => nameOf(r).toLowerCase().includes(q)))); };
const widest = v => { let b = 0, to = v.clone().add(V(0, 0, -5)); for (const d of DIRS) { const h = W.cast(v, d, 40, { doors: true }), l = h ? h.distance : inFoot(v.x, -v.z) ? 0 : 40; if (l > b) { b = l; to = v.clone().addScaledVector(d, 5); } } return to; }; // where the view is longest; indoors no wall at all means a hole
function reveal(r) { // the room's own floor back on, nothing else
  if (cutLvl) setCut(0); const g = groups[`${r.wing}_L${r.floor}`]; if (g?.visible === false) [...$('layers').querySelectorAll('button')].find(b => b._g?.[0] === g)?.click();
}
function goRoom(q) {
  const r = roomBy(q); if (!r) return false; reveal(r); const p = r.poly; let x = r.c[0], y = r.c[1]; if (!inPoly(p, x, y)) for (let k = 0; k < 400; k++) { const i = k % p.length, j = (k * 7 + 3) % p.length; x = (p[i][0] + p[j][0]) / 2; y = (p[i][1] + p[j][1]) / 2; if (inPoly(p, x, y)) break; }
  const ok = (a, b, g) => inPoly(p, a, -b) && g > r.z0 - .75 && g < r.z1 - 1, v = W.stand(x, -y, r.z0 + .9, { reach: 12, drop: 3, ok }) || W.stand(x, -y, r.z1 - .4, { reach: 12, drop: 9, ok }); if (!v) return false;
  endCmp(); setMode('walk'); look(v, widest(v)); return true;
}
// Go to a place picked on the map: floor 1, 2 or 3 of the building, or the open ground. r is the room under the pointer, if any.
const roomOn = (x, y, f) => R.rooms.find(r => r.floor === f && inPoly(r.poly, x, y)), off = (r, x, y) => { let b = 1e9, q = r.c; const p = r.poly; p.forEach((a, i) => { const c = p[(i + 1) % p.length], ex = c[0] - a[0], ey = c[1] - a[1], u = clamp(((x - a[0]) * ex + (y - a[1]) * ey) / (ex * ex + ey * ey || 1), 0, 1), d = Math.hypot(a[0] + ex * u - x, a[1] + ey * u - y); if (d < b) { b = d; q = [a[0] + ex * u, a[1] + ey * u]; } }); return [b, q]; };
function floorSpot(x, y, f) { // the nearest place to stand on that floor, first with elbow room and out of the way of doors, then anywhere that is clear
  const near = R.rooms.filter(r => r.floor === f).map(r => inPoly(r.poly, x, y) ? [0, [x, y], r] : [...off(r, x, y), r]).sort((a, b) => a[0] - b[0]).slice(0, 5);
  for (const [, q, r] of near) for (const room of [.45, 0]) { const v = W.stand(q[0], -q[1], r.z0 + .9, { reach: 7, drop: 1.8, ok: (a, b, g) => inPoly(r.poly, a, -b) && Math.abs(g - r.z0) < .35 && (!room || (W.clear(V(a, g + EYE, b), false, room) && W.doors.every(l => l.y0 > g + 2 || l.y1 < g || Math.hypot(a - l.x - l.ux * l.w / 2, b - l.z - l.uz * l.w / 2) > l.w / 2 + .5))) }); if (v) return [v, r]; }
  return null;
}
function groundSpot(x, y) { x = clamp(x, bounds[0] + 5, bounds[2] - 5); y = clamp(y, bounds[1] + 5, bounds[3] - 5); for (const t of [.35, 3]) { const v = W.stand(x, -y, groundZ(x, y) + 1, { reach: 45, ok: (a, b, g) => !inFoot(a, -b) && Math.abs(g - groundZ(a, -b)) < t }); if (v) return v; } return null; }
const outdoors = (x, y, f) => !roomOn(x, y, f) && !inFoot(x, y);
function travel(x, y, f) {
  const out = outdoors(x, y, f); let s = out ? groundSpot(x, y) : floorSpot(x, y, f); if (!out && (!s || groups[`${s[1].wing}_L${f}`]?.visible === false)) { const q = roomOn(x, y, f) || s?.[1]; if (q) { reveal(q); s = floorSpot(x, y, f); } if (!s) { $('allOn').click(); s = floorSpot(x, y, f); } } if (!s) return false; endCmp(); // the floor may have been switched off or sliced away
  const v = out ? s : s[0], r = out ? null : s[1];
  if (mode === 'orbit') { const t = v.clone().setY(v.y - EYE), d = cam.position.clone().sub(orbit.target).setY(0).normalize(), a0 = Math.atan2(d.z, d.x); for (const l of out ? [55, 80, 120, 180] : [38, 55, 80, 120]) for (const e of [.95, 1.2, .7]) for (let k = 0; k < 16; k++) { const a = a0 + (k % 2 ? 1 : -1) * Math.ceil(k / 2) * Math.PI / 8, p = V(t.x + Math.cos(a) * Math.cos(e) * l, t.y + Math.sin(e) * l, t.z + Math.sin(a) * Math.cos(e) * l); if (orbitOk(p)) { look(p, t); cam.lookAt(t); return true; } } return false; }
  let to; if (out) { const d = cam.getWorldDirection(V()).setY(0).normalize(); to = W.cast(v, d, 8, { doors: true }) ? widest(v) : v.clone().add(d); } else { to = V(r.c[0], v.y, -r.c[1]); if (v.distanceTo(to) < 1) to = widest(v); }
  setMode('walk'); look(v, to); return true;
}
travel.where = (x, y, f) => outdoors(x, y, f) ? { title: 'Outside', note: 'Click to stand here' } : { title: `No floor here at level ${f}`, note: 'Click for the nearest place to stand on this level' };
function goPoint(w) { // stand where a listed element can be seen, or hover off it if it is out of reach
  let doors = true; // first a place with no door leaf in the way, then one where it is
  const t = P(...w), r = roomAt(w[0], w[1], w[2] + .2) || R.rooms.find(q => w[2] > q.z0 - .4 && w[2] < q.z1 && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => inPoly(q.poly, w[0] + a * .7, w[1] + b * .7))), sees = v => { const d = t.clone().sub(v), l = d.length(), h = W.cast(v, d.normalize(), l, { doors }); return !h || h.distance > l - .6; }; endCmp();
  const ok = (a, b, g) => (!r || (g > r.z0 - .75 && g < r.z1 - 1 && roomAt(a, -b, g + .3))) && sees(V(a, g + EYE, b)); const roof = !r && inFoot(w[0], w[1]) && !W.cast(t.clone().add(V(0, .6, 0)), UP, 60); // on the outside of the roof: fly there
  let v; for (doors of [true, false]) { for (const near of roof ? [] : r ? [2.4, 1.5, .7] : [7, 4, 1.5]) if (v = W.stand(t.x, t.z, r ? r.z0 + 1.2 : w[2] + 1, { near, reach: near + 5, ok, drop: r ? 3 : inFoot(w[0], w[1]) ? 5 : 60 })) break; if (v) break; } if (v) { setMode('walk'); return look(v, t.y < v.y - 1 ? t.setY(v.y - .6) : t); }
  if (r && !sees(t.clone().add(V(0, .1, 0)))) { if (goRoom(r.code)) return look(cam.position.clone(), t); } setMode('fly'); for (const l of [9, 6, 4, 2.5, 14, 25]) for (const e of [.35, .1, .8]) for (const d of DIRS) { const q = t.clone().addScaledVector(d, l).add(V(0, l * e, 0)); if (W.clear(q, false) && sees(q)) return look(q, t); } if (r && goRoom(r.code)) return look(cam.position.clone(), t); look(P(...w).add(V(0, 12, 14)), t);
}
function land() { // Fly or Orbit to Walk: the floor just below if in a room, else the nearest open ground
  const p = cam.position, r = roomAt(p.x, -p.z, p.y), v = r && W.stand(p.x, p.z, p.y - .3, { ok: (a, b, g) => g > r.z0 - .75 && roomAt(a, -b, g + .3) }); return v || W.stand(p.x, p.z, groundZ(p.x, -p.z) + 1, { reach: 45, ok: (a, b) => !inFoot(a, -b) });
}
// A photograph over the model: photos.js calls these with the camera it was taken with.
function beginCmp(c, first) {
  document.exitPointerLock?.(); if (first) beginCmp.back = { mode, p: cam.position.clone(), to: mode === 'orbit' ? orbit.target.clone() : cam.position.clone().add(cam.getWorldDirection(V())) };
  setMode('fly'); cmp = c; cam.position.copy(P(...c.pos)); cam.rotation.set(c.pitch, c.yaw, c.roll); W.moveDoors(cam.position, 0, true, true); const d = cam.getWorldDirection(V());
  let r; for (const k of [0, .5, 1, 1.5, 2]) if (r = roomAt(c.pos[0] + d.x * k, c.pos[1] - d.z * k, c.pos[2])) break; setRoom(r); shadowDirty = true; plants.userData.update(cam.position, true); // from a doorway: the room it looks into
}
function leaveCmp() { if (!cmp) return; const b = beginCmp.back; cmp = null; resize(); setMode(b.mode); look(b.p, b.to); }
const endCmp = () => pics?.close();
function startCmp(k) { // model_source/build.sh and work/cmp.py: the model alone from the aerial cameras of rooms.json
  const { pos, R: M, fov: a, shift, res: [w, h] } = R.cams[k], e = new THREE.Euler().setFromRotationMatrix(new THREE.Matrix4().set(M[0][0], M[0][1], M[0][2], 0, M[2][0], M[2][1], M[2][2], 0, -M[1][0], -M[1][1], -M[1][2], 0, 0, 0, 0, 1), 'YXZ');
  beginCmp({ pos, shift, yaw: e.y, pitch: e.x, roll: e.z, aspect: h / w, f: .5 / Math.tan(a * Math.PI / 360) }, !cmp); resize();
}
// Internal resolution: so many lines however big the window is, stretched to fit by the browser. quality (adaptive) only ever lowers it.
const LINES = { 720: 720, 1080: 1080, full: 1e5 }; let quality = 1, res = Q.get('res') || String(store.get('res', '720')); if (!LINES[res]) res = '720';
const basePR = h => Q.has('test') && !Q.has('res') ? 1 : Math.min(devicePixelRatio || 1, LINES[res] / h), lowest = h => clamp(480 / (basePR(h) * h), .55, 1); // never under 480 lines
function resize() {
  let w = Math.max(2, innerWidth), h = Math.max(2, innerHeight); if (cmp) [w, h] = pics.size(cmp, w, h); resize.h = h; renderer.setPixelRatio(basePR(h) * quality); renderer.setSize(w, h); cam.aspect = w / h; cam.fov = cam.aspect < 1 ? Math.min(85, fov * 1.2) : fov;
  cv.style.bottom = cmp ? innerHeight - h - Math.max(0, (innerHeight - $('pbar').offsetHeight - h) / 2) + 'px' : ''; cv.style.top = cmp ? 'auto' : ''; cam.near = .06; if (cmp) pics.lens(cmp, cv); cam.updateProjectionMatrix(); if (cmp?.shift) { const e = cam.projectionMatrix.elements; e[8] = 2 * cmp.shift[0]; e[9] = 2 * cmp.shift[1] * cam.aspect; cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); }
}
const cutAt = f => { const z = R.rooms.filter(r => r.wing === 'MainHouse' && r.floor === f).map(r => r.z0).sort((a, b) => a - b); return z.length ? z[z.length >> 1] + [0, 2.1, 1.8, 1.5][f] : 1e4; }; // slice height above that floor
function setCut(n) { cutLvl = n % 4; clip.constant = cutLvl ? cutAt(cutLvl) : 1e4; W.cut = clip.constant; layersChanged = true; $('cut').textContent = ['Slice through a floor', 'Sliced at level 1', 'Sliced at level 2', 'Sliced at level 3'][cutLvl]; $('cut').classList.toggle('on', !!cutLvl); shadowDirty = true; }
function layerUI() {
  const e = $('layers'); e.innerHTML = '<span></span><span>L1</span><span>L2</span><span>L3</span><span>Roof</span>';
  for (const w in WN) { const l = document.createElement('button'); l.textContent = WN[w].replace('Main House', 'Main'); l.title = 'Show or hide the whole ' + WN[w]; e.append(l); const bs = []; for (const f of ['L1', 'L2', 'L3', 'Roof']) { const g = groups[`${w}_${f}`]; if (!g) { e.append(document.createElement('span')); continue; } const b = document.createElement('button'); b.textContent = f; b.className = 'on'; b.setAttribute('aria-label', `${WN[w]} ${f}`); b._g = [g, ...(f === 'L1' && groups[w + '_Portico'] ? [groups[w + '_Portico']] : []), ...(f === 'Roof' ? ['L1', 'L2', 'L3'].flatMap(l => [groups[`${w}_${l}_CeilingSlab`], groups[`${w}_${l}_Ceiling_nocollide`]]).filter(Boolean) : [])]; /* the ceilings under a roof come off with it */ b.onclick = () => { const v = !b._g[0].visible; b._g.forEach(q => q.visible = v); b.classList.toggle('on', v); b.setAttribute('aria-pressed', v); shadowDirty = layersChanged = true; }; bs.push(b); e.append(b); } l.onclick = () => { const v = !bs.some(b => b._g[0].visible); bs.forEach(b => { if (b._g[0].visible !== v) b.click(); }); }; }
}
let ruler = false, r0 = null;
const aim = () => W.cast(cam.position, cam.getWorldDirection(V()), 60, { doors: true });
const tell = t => { $('mtxt').textContent = t; measured = ruler ? t : ''; help(); };
function measure() { const h = aim(); if (!h) return tell('Nothing within 60 m. Aim at a surface.'); if (!r0) { r0 = h.point.clone(); ml.children.forEach(o => o.geometry.dispose()); ml.clear(); const o = new THREE.Points(new THREE.BufferGeometry().setFromPoints([r0]), new THREE.PointsMaterial({ color: 0xffd54a, size: 9, sizeAttenuation: false, depthTest: false, toneMapped: false })); o.renderOrder = 9; ml.add(o); return tell('First point set. Click the second.'); } const a = r0, b = h.point; r0 = null; ml.children.forEach(o => o.geometry.dispose()); ml.clear(); const o = new THREE.Line(new THREE.BufferGeometry().setFromPoints([a, b]), new THREE.LineBasicMaterial({ color: 0xffd54a, depthTest: false, toneMapped: false })); o.renderOrder = 9; ml.add(o); tell(`${a.distanceTo(b).toFixed(2)} m (level ${Math.hypot(a.x - b.x, a.z - b.z).toFixed(2)} m, height ${Math.abs(a.y - b.y).toFixed(2)} m)`); }
function csv() { const q = s => `"${String(s ?? '').replace(/"/g, '""')}"`, o = [['Type', 'Room', 'Item', 'x (m)', 'y (m)', 'z (m)', 'Area m2']]; for (const r of R.rooms) if (uses[r.code]) o.push(['Room use', r.code, USES[uses[r.code]], ...r.c, r.z0, r.area]); for (const m of marks) o.push(['Marker', m.r || '', MK[m.t][0], m.p[0].toFixed(2), (-m.p[2]).toFixed(2), m.p[1].toFixed(2), '']); const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([o.map(r => r.map(q).join(',')).join('\n')], { type: 'text/csv' })); a.download = 'coollattin-planning.csv'; a.click(); }
function letGo() { for (const k in keys) keys[k] = false; pad.x = pad.y = 0; }
function ui() {
  layerUI(); $('mWalk').onclick = () => { endCmp(); if (mode === 'walk') return; if (mode === 'orbit' && left && W.clear(left[0], true)) { setMode('walk'); return look(left[0], left[0].clone().add(left[1])); } const v = land(), d = cam.getWorldDirection(V()).setY(0).normalize(); if (!v) return spot(0); setMode('walk'); look(v, v.clone().add(d)); }; $('mFly').onclick = () => { endCmp(); face(cam.getWorldDirection(V())); setMode('fly'); }; $('mOrbit').onclick = () => { endCmp(); if (mode !== 'orbit') setMode('orbit'); };
  $('res').value = res; $('res').onchange = e => { res = e.target.value; store.set('res', res); quality = 1; AQ.off = 0; AQ.calm = AQ.was = 0; resize(); e.target.blur(); };
  $('fov').value = fov; $('fov').oninput = e => { fov = +e.target.value; store.set('fov', fov); if (!cmp) resize(); };
  $('spots').innerHTML = '<option value="">Go to a viewpoint…</option>' + SPOTS.map((s, i) => `<option value="${i}">${s[0]}</option>`).join(''); $('spots').onchange = e => { if (e.target.value !== '') spot(+e.target.value); e.target.value = ''; e.target.blur(); };
  $('codes').innerHTML = R.rooms.map(r => `<option value="${r.code}">${nameOf(r)}</option>`).join(''); $('find').onchange = e => { if (!e.target.value.trim()) return e.target.setCustomValidity(''); e.target.setCustomValidity(!roomBy(e.target.value) ? 'No room with that code or name' : goRoom(e.target.value) ? '' : 'There is no clear floor to stand on in that room'); e.target.reportValidity(); if (e.target.validity.valid) { e.target.value = ''; e.target.blur(); } };
  $('cut').onclick = () => setCut(cutLvl + 1); $('allOn').onclick = () => { setCut(0); $('layers').querySelectorAll('button').forEach(b => { if (b._g && !b._g[0].visible) b.click(); }); }; setCut(0);
  $('sPhoto').onclick = () => { setSky('photo'); expUser = 0; $('exp').value = 0; }; $('sSun').onclick = () => setSky('sun'); for (const k of ['day', 'hr']) $(k).oninput = () => setSky('sun'); $('exp').oninput = e => expUser = +e.target.value;
  $('use').innerHTML = Object.entries(USES).map(([k, v]) => `<option value="${k}">${v}</option>`).join(''); $('use').onchange = e => { if (!room) { e.target.value = ''; return tell('Stand in a room first.'); } const r = room; if (e.target.value) uses[r.code] = e.target.value; else delete uses[r.code]; store.set('uses', uses); room = null; setRoom(r); drawTint(); e.target.blur(); }; $('tint').onclick = () => { tintOn = !tintOn; $('tint').classList.toggle('on', tintOn); $('tintK').hidden = !tintOn; drawTint(); }; $('tintK').innerHTML = Object.entries(USES).filter(([k]) => k).map(([k, v]) => `<span style="display:inline-block;width:49%"><i style="display:inline-block;width:9px;height:9px;background:${UC[k]};margin-right:5px"></i>${v}</span>`).join('') + 'Grey: no use set. From outside, slice through a floor to see the colours.';
  $('mk').innerHTML = MK.map((m, i) => `<span style="display:inline-block;width:49%"><i style="display:inline-block;width:9px;height:9px;border-radius:50%;background:${m[1]};margin-right:5px"></i>${i + 1} ${m[0]}</span>`).join(''); $('ruler').onclick = () => { if (mode === 'orbit') return tell('Measuring works in Walk and Fly.'); ruler = !ruler; r0 = null; $('ruler').classList.toggle('on', ruler); tell(!ruler ? '' : document.pointerLockElement === cv ? 'Aim and click two points.' : 'Click the view once to take hold of it, then aim and click two points.'); if (!ruler) ml.clear(); }; $('csv').onclick = csv;
  addEventListener('pointerup', () => { if (!cmp && document.activeElement?.type === 'range') document.activeElement.blur(); }); // the walking keys work again after a slider was dragged
  // look: pointer lock after a click, or plain dragging (also a finger) when the pointer is free
  let drag = null; cv.style.touchAction = 'none'; const locked = () => document.pointerLockElement === cv, turn = (x, y, k) => { yaw -= x * k; pitch = clamp(pitch - y * k, -1.5, 1.5); };
  cv.addEventListener('pointerdown', e => { document.activeElement?.blur?.(); if (mode === 'orbit' || cmp || locked()) return; if (drag) { pad.y = 1; return; } drag = { id: e.pointerId, x: e.clientX, y: e.clientY, far: 0 }; try { cv.setPointerCapture(e.pointerId); } catch { /* synthetic pointer */ } });
  addEventListener('pointermove', e => { if (!drag || e.pointerId !== drag.id || locked()) return; const x = e.clientX - drag.x, y = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; drag.far += Math.abs(x) + Math.abs(y); if (mode !== 'orbit') turn(-x, -y, .0034); });
  const up = e => { pad.y = 0; if (!drag || e.pointerId !== drag.id) return; const click = drag.far < 5 && e.type === 'pointerup' && e.pointerType === 'mouse'; drag = null; if (click && started && mode !== 'orbit' && !cmp) cv.requestPointerLock()?.catch?.(() => { }); }; addEventListener('pointerup', up); addEventListener('pointercancel', up);
  cv.addEventListener('mousedown', e => { if (locked() && e.button === 0 && !cmp) { if (ruler) measure(); else red.pick(cam.position, cam.getWorldDirection(V())); } });
  cv.addEventListener('mousemove', e => { if (!locked() && !drag) { const r = cv.getBoundingClientRect(); red.hover(new THREE.Vector2((e.clientX - r.left) / r.width * 2 - 1, 1 - (e.clientY - r.top) / r.height * 2), e); } });
  document.addEventListener('mousemove', e => { if (!locked() || mode === 'orbit' || Math.abs(e.movementX) + Math.abs(e.movementY) > 600) return; turn(e.movementX, e.movementY, .0021); }); // Chrome sometimes reports one huge false jump
  document.addEventListener('pointerlockchange', () => { if (!locked()) letGo(); else if (ruler && !r0) return tell('Aim and click two points.'); help(); }); document.addEventListener('visibilitychange', () => { if (document.hidden) letGo(); });
  addEventListener('keydown', e => { if (/INPUT|SELECT|TEXTAREA/.test(document.activeElement?.tagName) || e.metaKey || e.ctrlKey || e.altKey) return; keys[e.code] = true; if (/^Arrow|Space/.test(e.code) && mode !== 'orbit') e.preventDefault(); if (e.repeat) return; if (e.code === 'KeyT') { torch.on = !torch.on; torch.intensity = torch.on ? 16 : 0; help(); } if (e.code === 'KeyR') $('ruler').click(); if (e.code === 'KeyM' && started) map.open();
    if (/^Digit[1-9]$/.test(e.code) && mode !== 'orbit' && $('mk').closest('details').open) { const h = aim(), d = cam.getWorldDirection(V()); if (h) { const r = roomAt(h.point.x - d.x * .1, -h.point.z + d.z * .1, h.point.y - d.y * .1); marks.push({ t: +e.code[5] - 1, p: h.point.toArray(), r: r?.code }); drawMarks(); tell(`Marker placed: ${MK[+e.code[5] - 1][0]}. Backspace while aiming at it removes it.`); } }
    if (e.code === 'Backspace' && mk.children.length && mode !== 'orbit') { e.preventDefault(); const ray = new THREE.Raycaster(cam.position, cam.getWorldDirection(V()), 0, (aim()?.distance ?? 60) + .1), h = ray.intersectObjects(mk.children)[0]; if (h) { marks.splice(h.object.userData.i, 1); drawMarks(); } } });
  addEventListener('keyup', e => { keys[e.code] = false; if (/^Meta/.test(e.code)) letGo(); }); addEventListener('blur', letGo); /* macOS drops key-up events while Cmd is held */ addEventListener('resize', resize); drawMarks();
}
const near = V();
let last = performance.now(), frames = 0, fpsT = 0, fps = 0;
function step(dt) {
  dt = clamp(dt, 0, .1); shadowAge += dt; if (!cmp && started) sim(dt); const p = cam.position;
  uFloor.value = !room && !cmp && (cutLvl || Object.values(groups).some(g => !g.visible)) ? .16 : .014; // opened-up building seen from outside: light the rooms, but not what stands in daylight already
  { const d = room || uFloor.value > .1 ? 0 : 1; uDark.value += (d - uDark.value) * (1 - Math.exp(-5 * dt)); }
  for (const o of merge.indoor) { const b = o.geometry.boundingSphere; o.visible = uFloor.value > .1 || o.localToWorld(near.copy(b.center)).distanceTo(p) < b.radius + 25; }
  wind.value += dt; if (!cmp) setRoom(mode === 'orbit' ? undefined : roomAt(p.x, -p.z, p.y) ?? (room && inFoot(p.x, -p.z) && p.y > room.z0 && p.y < room.z1 + .3 ? room : undefined)); // a doorway still belongs to the room just left
  cam.updateMatrixWorld(); red?.update(); plants.userData.update(p, false, cam); grass.userData.cp.copy(p); const high = p.y - groundZ(clamp(p.x, L.cover[0], L.cover[2]), clamp(-p.z, L.cover[1], L.cover[3])); grass.visible = high < 14 && !(room && high > 3); torch.position.copy(p); light(); adapt(dt); torch.intensity = torch.on ? 16 / Math.max(1, renderer.toneMappingExposure) : 0; if (skyMesh) skyMesh.position.copy(p); if ((mapT += dt) > .12 && !cmp) { mapT = 0; map.small(); }
}
// Resolution follows the measured frame time: down when slow, back up after a calm spell, and left alone if lowering it does not help.
const AQ = { t: 0, n: 0, calm: 0, wait: 3, was: 0, off: 0 };
function adaptive(ms) {
  if (ms > 250) { AQ.t = AQ.n = 0; return; } AQ.t += ms; if (++AQ.n < 40) return; const f = AQ.t / AQ.n; AQ.t = AQ.n = 0; if (AQ.off > 0) { AQ.off--; return; }
  const set = q => { quality = q; resize(); };
  const lo = lowest(resize.h); if (f > 22 && quality > lo + .01) { if (AQ.was && f > AQ.was * .95 && quality < .8) { AQ.off = 60; AQ.was = 0; return set(1); } AQ.was = f; AQ.calm = 0; if (AQ.up) { AQ.wait = Math.min(40, AQ.wait * 2); AQ.up = false; } set(Math.max(lo, quality * .85)); }
  else if (f < 17.6) { AQ.was = 0; if (quality < 1 && ++AQ.calm >= AQ.wait) { AQ.calm = 0; AQ.up = true; set(Math.min(1, quality / .85)); } }
}
function loop(t) { requestAnimationFrame(loop); const ms = t - last; fpsT += ms; last = t; if (++frames % 30 === 0) { fps = 30000 / fpsT; fpsT = 0; } if (started) adaptive(ms); step(ms / 1000); renderer.render(scene, cam); }
let grass;
async function init() {
  const say = s => $('load').textContent = s; resize(); const tx = new THREE.TextureLoader(); [L, R] = await Promise.all(['land.json', 'rooms.json'].map(f => fetch(A + f).then(r => { if (!r.ok) throw Error(f + ' ' + r.status); return r.json(); }))); estate.load(L); gImg = await new Promise((k, j) => { const i = new Image(); i.onload = () => k(i); i.onerror = j; i.src = A + 'ground.jpg'; });
  await photoSky(); say('Laying out the grounds…'); await terrain(tx); say('Building the house…'); await loadHouse(p => say(p ? `Building the house… ${Math.min(99, p * 100 | 0)}%` : 'Building the house…')); say('Planting trees…'); await new Promise(r => setTimeout(r, 20)); plants = buildPlants(renderer, L.trees, scene, wind); for (const t of L.trees) { const h = t[4] * (.9 + t[5] * .25), [r, H] = [[.46, 6], [.34, 18], [1.1, 1.9], [.42, 11]][t[3]]; W.addTrunk(t[0], -t[1], t[2] - 1, t[2] + H * h, r * h); } { const f = L.far; bounds.splice(0, 4, f.x0 + 20, f.y0 + 20, f.x0 + (f.n[0] - 1) * f.step - 20, f.y0 + (f.n[1] - 1) * f.step - 20); } grass = grassBlades(); setSky('photo'); red = await redMarks({ url: A + 'unsure.json', scene, rooms: R.rooms, clips, $, store, goRoom, goPoint, inPoly, cast: W.cast, room: roomBy }); red.camera(cam); pics = await photos({ $, cam, begin: beginCmp, end: leaveCmp, resize }); map = makeMap({ $, rooms: R.rooms, cover: L.cover, north: L.north, img: gImg, inPoly, nameOf, wing: r => WN[r.wing], fill: r => UC[uses[r.code]], red, travel, closing: () => { document.exitPointerLock?.(); letGo(); }, me: () => { const x = cam.position.x, y = -cam.position.z, z = cam.position.y, near = !room && z > 15 ? 1 : z > 11 ? 3 : z > 5.2 ? 2 : 1; /* from the air: level 1, the one every wing has */ return { x, y, yaw: mode === 'orbit' ? Math.atan2(cam.position.x - orbit.target.x, cam.position.z - orbit.target.z) : yaw, room, near, floor: room ? room.floor : mode !== 'orbit' && inFoot(x, y) && z < 14 ? near : 'G' }; } }); W.onLost = p => { p.copy(W.stand(SPOTS[0][2][0], -SPOTS[0][2][1], 50) || SKY[0]); }; SPOTS.push(...estate.spots(groundZ)); estate.ui({ scene, $, store, L, groundZ, V }); map.layer({ label: 'Estate', draw: (c, s) => estate.map(c, s), view: () => estate.view(L) }); if (R.added?.length) map.layer({ label: 'Added doors', draw: (c, s, { big, floor }) => { // on no floor plan, told by the owner: magenta, like work/mark_plan.py
    for (const d of R.added) if (d.floor === floor) { const [x0, y0] = d.a, [x1, y1] = d.b, [u, v] = d.out, t = .8; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.lineTo(x1 - u * t, y1 - v * t); c.lineTo(x0 - u * t, y0 - v * t); c.closePath(); c.fillStyle = c.strokeStyle = '#d6008c'; c.lineWidth = Math.max(.15, 3 / s); c.fill(); c.stroke();
      if (big && s > 9) { c.save(); c.translate((x0 + x1) / 2 + u * (.3 + 6 / s), (y0 + y1) / 2 + v * .5); c.scale(1 / s, -1 / s); c.font = '600 11px sans-serif'; c.textAlign = u < 0 ? 'right' : 'left'; c.lineWidth = 3; c.strokeStyle = '#fff'; c.strokeText('Added door', 0, 4); c.fillText('Added door', 0, 4); c.restore(); } } } }); ui();
  setMode('orbit'); orbitHome(); say(`${R.rooms.length} rooms, five wings, and the estate around them.`); $('go').hidden = false;
  const go = i => { started = true; $('start')?.remove(); letGo(); for (const k of ['panel', 'map', 'help']) $(k).hidden = false; spot(i); }; $('goW').onclick = () => go(0); $('goF').onclick = () => go(10);
  window.app = { map, travel, go, spot, goRoom, pics, startCmp, setSky, setCut, look: (p, t) => look(P(...p), P(...t)), setMode, step, sim, keys, cam, renderer, scene, groups, doors: W.doors, render: () => renderer.render(scene, cam), W, BODY, orbit, red, goPoint, stats: loadHouse.stats, ghosts: merge.ghosts, cutY: () => W.cut, quality: () => quality, adaptive, torch, tint, pins: () => mk.children.length, lines: () => ml.children.length, locked: () => document.pointerLockElement === cv, marks: () => marks, R: () => R, groundZ, inFoot, roomAt, mode: () => mode, view: () => ({ yaw, pitch }), info: () => ({ fps: Math.round(fps), p: cam.position.toArray().map(v => +v.toFixed(2)), room: room?.code, amb: +amb.toFixed(3), exp: +renderer.toneMappingExposure.toFixed(2), tris: renderer.info.render.triangles, calls: renderer.info.render.calls }), floorAt: (x, y, z) => W.floor(x, -y, z), solar, turn: (a, b) => { yaw = a; pitch = b; } };
  if (Q.has('test')) { step(0); renderer.render(scene, cam); } else requestAnimationFrame(t => { last = t; loop(t); }); document.title = 'Coollattin House – 3D explorer';
}
init().catch(e => { console.error(e); $('load').textContent = 'Could not load: ' + e.message + '. Open this through the launcher, not by double-clicking index.html.'; });
