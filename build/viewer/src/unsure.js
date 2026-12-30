// Red overlay: places nobody could confirm from a photograph, scan or video. Reads assets/unsure.json; a missing or broken file just means an empty list.
// Entry: { code, floor, what, where: [x, y, z] | null, status, why, poly?, z0?, z1? } in plan metres.
import * as THREE from 'three';
const num = v => typeof v === 'number' && Number.isFinite(v), RED = 0xe0261b, SAY = { partial: 'partly seen', plan_only: 'on the plan only', none: 'no evidence' };
const floorOf = f => { const m = /^(?:\w+ )?L?(\d)$/i.exec(f ?? ''); return m ? +m[1] : /^roof$/i.test(f) ? 'Roof' : f ?? ''; }; // 2, "2", "L2" and "EW L2" are all level 2
export async function redMarks({ url, scene, rooms, clips, $, store, goRoom, goPoint, inPoly, cast, room }) {
  let raw = []; try { const r = await fetch(url); if (r.ok) raw = JSON.parse(await r.text()); } catch { /* no list */ }
  const G = new THREE.Group(); G.name = 'Unverified'; G.visible = !!store.get('red', false); scene.add(G);
  const list = (Array.isArray(raw) ? raw : []).filter(e => e && typeof e === 'object').map(e => {
    const where = Array.isArray(e.where) && e.where.length === 3 && e.where.every(num) ? e.where : null, r = room(e.code ?? '') || null, poly = Array.isArray(e.poly) && e.poly.length > 2 && e.poly.every(p => Array.isArray(p) && num(p[0]) && num(p[1])) ? e.poly : null;
    const whole = poly || (r && (!where || e.status !== 'partial') ? r.poly : null), z0 = num(e.z0) ? e.z0 : r ? r.z0 : where ? where[2] : 0, z1 = num(e.z1) ? e.z1 : r ? r.z1 : z0 + 3; // a "partial" entry with a position marks the element, not the whole room
    const mid = (r && !poly ? r.c : whole ? whole.reduce((a, p) => [a[0] + p[0] / whole.length, a[1] + p[1] / whole.length], [0, 0]) : null);
    return { code: String(e.code ?? 'Unnamed'), what: String(e.what ?? ''), why: String(e.why ?? ''), status: String(e.status ?? 'none'), floor: r?.floor ?? floorOf(e.floor), where, r, whole, z0, z1, pin: where || (mid && [mid[0], mid[1], z0 + 1.4]) };
  });
  // ---------- red floor and walls
  const mat = (o, side) => new THREE.MeshBasicMaterial({ color: RED, transparent: true, opacity: o, side, depthWrite: false, clippingPlanes: clips, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), floorM = mat(.42, THREE.DoubleSide), wallM = mat(.24, THREE.DoubleSide), seen = new Set();
  for (const e of list) {
    if (!e.whole) continue; const k = JSON.stringify([e.whole, e.z0]); if (seen.has(k)) continue; seen.add(k); // one tint however many entries a room has
    const f = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(e.whole.map(p => new THREE.Vector2(p[0], p[1])))), floorM); f.rotation.x = -Math.PI / 2; f.position.y = e.z0 + .02;
    const P = [], n = e.whole.length; for (let i = 0; i < n; i++) { const a = e.whole[i], b = e.whole[(i + 1) % n]; for (const [q, z] of [[a, e.z0], [b, e.z0], [b, e.z1], [a, e.z0], [b, e.z1], [a, e.z1]]) P.push(q[0], z, -q[1]); }
    const w = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(P, 3)), wallM); f.renderOrder = w.renderOrder = 6; G.add(f, w);
  }
  // ---------- pins
  const c = document.createElement('canvas'); c.width = c.height = 96; const x = c.getContext('2d'); x.fillStyle = '#e0261b'; x.strokeStyle = '#fff'; x.lineWidth = 6; x.beginPath(); x.arc(48, 40, 32, .8, Math.PI - .8, true); x.lineTo(48, 91); x.closePath(); x.fill(); x.stroke(); x.fillStyle = '#fff'; x.font = '700 42px sans-serif'; x.textAlign = 'center'; x.fillText('?', 48, 55);
  const spriteOf = c => { const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; return new THREE.SpriteMaterial({ map: tex, sizeAttenuation: false, toneMapped: false, depthWrite: false, clippingPlanes: clips }); }, pm = spriteOf(c), pins = [];
  for (const e of list) if (e.pin) { const s = new THREE.Sprite(pm); s.center.set(.5, .05); s.scale.setScalar(.05); s.position.set(e.pin[0], e.pin[2], -e.pin[1]); s.renderOrder = 8; s.userData.e = e; pins.push(s); G.add(s); }
  // From outside, pins that would overlap on screen become one badge with their number; coming closer splits it again.
  const badges = [], faces = new Map(), v = new THREE.Vector3(), face = n => { if (!faces.has(n)) { const c = document.createElement('canvas'); c.width = c.height = 96; const x = c.getContext('2d'); x.fillStyle = '#e0261b'; x.strokeStyle = '#fff'; x.lineWidth = 6; x.beginPath(); x.arc(48, 48, 43, 0, 7); x.fill(); x.stroke(); x.fillStyle = '#fff'; x.font = `700 ${n > 99 ? 38 : 48}px sans-serif`; x.textAlign = 'center'; x.fillText(n, 48, n > 99 ? 62 : 65); const m = spriteOf(c); m.depthTest = false; faces.set(n, m); } return faces.get(n); };
  const cluster = () => {
    const sets = []; if (through) for (const s of pins) { v.copy(s.position).project(cam); if (v.z > 1) { s.visible = false; continue; } const x = v.x * cam.aspect, y = v.y, near = sets.find(q => Math.hypot(q.x - x, q.y - y) < .11); if (near) near.pins.push(s); else sets.push({ x, y, pins: [s] }); } else for (const s of pins) s.visible = true;
    let n = 0; for (const { pins: P } of sets) { const one = P.length === 1; for (const s of P) s.visible = one; if (one) continue; let b = badges[n]; if (!b) { badges.push(b = new THREE.Sprite(pm)); b.renderOrder = 9; G.add(b); } n++; b.visible = true; b.material = face(P.length); b.scale.setScalar(.058); b.position.set(0, 0, 0); for (const s of P) b.position.addScaledVector(s.position, 1 / P.length); b.userData.group = P.map(s => s.userData.e); }
    for (; n < badges.length; n++) badges[n].visible = false;
  };
  // ---------- text
  const tip = $('tip'), ray = new THREE.Raycaster(); let through = false, cam = null, off = 0;
  const line = (t, el = 'div') => { const d = document.createElement(el); d.textContent = t; return d; }, title = e => `${e.code}${e.r?.name ? ' ' + e.r.name : ''}`;
  const say = (e, px, py) => { tip.replaceChildren(); if (!e) { tip.hidden = true; return; } if (Array.isArray(e)) tip.append(line(`${e.length} unverified places here`, 'b'), ...e.slice(0, 7).map(q => line(`${title(q)}: ${q.what.length > 60 ? q.what.slice(0, 58) + '…' : q.what}`, 'small')), line(e.length > 7 ? `and ${e.length - 7} more. Zoom in, or use the list.` : 'Zoom in to separate them.', 'small')); else tip.append(line(title(e), 'b'), line(e.what), line(`${SAY[e.status] || e.status}${e.why ? '. ' + e.why : ''}`, 'small')); tip.hidden = false; tip.style.left = Math.min(px + 14, innerWidth - 290) + 'px'; tip.style.top = Math.min(py + 14, innerHeight - tip.offsetHeight - 10) + 'px'; };
  const hit = () => { if (!G.visible) return null; const h = ray.intersectObjects([...badges, ...pins].filter(s => s.visible)).sort((a, b) => b.object.renderOrder - a.object.renderOrder || a.distance - b.distance)[0]; if (!h) return null; if (!through) { const o = ray.ray.origin, d = h.object.position.clone().sub(o), l = d.length(), w = cast(o, d.normalize(), l); if (w && w.distance < l - .3) return null; } return h.object.userData.group || h.object.userData.e; };
  const api = {
    list, camera: q => cam = q, group: G, badges, update: () => { if (G.visible && cam) cluster(); },
    mode: m => { through = m === 'orbit'; for (const q of [floorM, wallM, pm]) q.depthTest = !through; floorM.opacity = through ? .3 : .42; wallM.opacity = through ? .1 : .24; say(null); }, // from outside the red shows through the building
    set: v => { G.visible = v; store.set('red', v); $('red').classList.toggle('on', v); $('red').setAttribute('aria-pressed', v); $('redKey').hidden = !v; if (!v) say(null); },
    hover: (xy, ev) => { if (!G.visible || !cam) return; ray.setFromCamera(xy, cam); say(hit(), ev.clientX, ev.clientY); },
    pick: (o, d) => { if (!G.visible) return; ray.camera = cam; ray.set(o, d); const e = hit(); clearTimeout(off); say(e, innerWidth / 2, innerHeight / 2); if (e) off = setTimeout(() => say(null), 7000); },
    go: i => { const e = list[i]; if (!e) return false; api.set(true); if (e.where) goPoint(e.where); else if (e.r) goRoom(e.r.code); else if (e.pin) goPoint(e.pin); else return false; clearTimeout(off); say(e, innerWidth / 2, innerHeight / 2); off = setTimeout(() => say(null), 7000); return true; },
    about: r => { const n = list.filter(e => e.r === r).length; return n ? [['Unverified items', n]] : []; },
    map: (g, f, s) => { if (!G.visible) return; for (const e of list) { const lv = +e.floor || (e.pin ? rooms.find(r => e.pin[2] > r.z0 - .4 && e.pin[2] < r.z1 + .25 && inPoly(r.poly, e.pin[0], e.pin[1]))?.floor : 0); if (lv && lv !== f) continue; if (e.whole) { g.beginPath(); e.whole.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); g.fillStyle = 'rgba(224,38,27,.45)'; g.fill(); } if (e.pin) { g.beginPath(); g.arc(e.pin[0], e.pin[1], 6 / s, 0, 7); g.fillStyle = '#e0261b'; g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 1.5 / s; g.stroke(); } } },
  };
  // ---------- panel
  $('red').onclick = () => api.set(!G.visible); $('redN').textContent = list.length ? `${list.length} place${list.length > 1 ? 's' : ''} no photograph, scan or video confirms. Choose one to go there.` : 'Nothing is listed as unverified.';
  $('red').disabled = !list.length; const by = new Map(); list.forEach((e, i) => { const k = e.floor === 0 ? 'Below level 1' : e.floor === '' ? 'Outside or general' : e.floor === 'Roof' ? 'Roof' : 'Level ' + e.floor; if (!by.has(k)) by.set(k, []); by.get(k).push(i); });
  for (const k of [...by.keys()].sort()) { $('redL').append(line(k, 'small')); for (const i of by.get(k)) { const e = list[i], b = line(title(e), 'button'), can = e.where || e.r || e.pin; b.append(line(e.what || SAY[e.status] || e.status, 'small')); b.title = `${SAY[e.status] || e.status}. ${e.why}`; b.disabled = !can; b.onclick = () => { api.go(i); b.blur(); }; $('redL').append(b); } }
  api.set(G.visible && !!list.length); return api;
}
