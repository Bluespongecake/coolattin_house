// The small map, and the large one that opens over the view (M, or the corner button). A click on either takes you to that place, on the floor it shows.
// Everything is drawn in plan metres (x along the south front, y towards the north range); the N arrow is true north.
// Hooks for other modules (also on window.app.map):
//   map.layer({ draw(c, s, { big, floor }), label?, get?, set?, view?, under? })  draw: 2D context already in plan metres, s = pixels per metre, so 2 / s is
//       two pixels wide. label adds a switch to the large map (get/set tie it to a switch of your own). view() may return { x, y, s } to take over the
//       small map outdoors. Layers are drawn over the ground and over the rooms; under: true puts one beneath the rooms.
//   map.mark({ x, y, floor?, title, colour?, icon?, open() })  a round mark that can be hovered and clicked; floor 1, 2, 3, or none for every floor.
//   map.draw()  after something of yours has changed.   map.open(x?, y?)   map.close()   map.travel(x, y, floor)
const CSS = `#map{cursor:pointer}#big{position:absolute;inset:0;background:rgba(8,10,8,.55);z-index:20}#big>div{position:absolute;inset:5vh 5vw;background:#1b1f1a;border:1px solid var(--ln);border-radius:10px;overflow:hidden;display:flex;flex-direction:column}
#big canvas{position:static;inset:auto;margin:0;flex:1;min-height:0;width:100%;touch-action:none;cursor:crosshair}#big nav{display:flex;flex-wrap:wrap;gap:6px;padding:8px 10px;align-items:center;border-bottom:1px solid var(--ln)}#big nav b{font:600 15px Georgia,serif;margin-right:6px}#big nav i{flex:1}
#bigTip{position:absolute;pointer-events:none;background:rgba(20,23,20,.94);border:1px solid var(--ln);border-radius:6px;padding:5px 9px;max-width:280px}#bigTip small{display:block}#mapBig{position:absolute;top:16px;right:16px;padding:2px 8px;background:var(--bg)}#map[hidden]+#mapBig,.shot #mapBig,.shot #big{display:none}`;
const FL = [[1, 'L1'], [2, 'L2'], [3, 'L3'], ['G', 'Grounds']];
export function makeMap({ $, rooms, cover, north, img, inPoly, nameOf, wing, fill, me, red, travel, closing }) {
  const st = document.createElement('style'); st.textContent = CSS; document.head.append(st);
  const small = $('map'), sc = small.getContext('2d'), root = document.createElement('div'); root.id = 'big'; root.hidden = true; root.setAttribute('role', 'dialog'); root.setAttribute('aria-label', 'Map');
  root.innerHTML = '<div><nav><b>Map</b></nav><canvas tabindex="0" aria-label="Plan. Click a place to go there"></canvas><div id="bigTip" hidden></div></div>'; document.body.append(root);
  const box = root.firstChild, nav = box.querySelector('nav'), cv = box.querySelector('canvas'), c = cv.getContext('2d'), tip = box.querySelector('#bigTip'), layers = [], marks = [];
  let v = { x: 0, y: 0, s: 8 }, floor = 2, hover = null, W = 1, H = 1; const clamp = (a, b, q) => Math.max(b, Math.min(q, a));
  const btn = (t, f, title) => { const b = document.createElement('button'); b.textContent = t; b.onclick = () => { f(); cv.focus({ preventScroll: true }); }; if (title) b.title = title; nav.append(b); return b; };
  const fb = FL.map(([f, t]) => btn(t, () => setFloor(f, true))); const redB = btn('Unverified (red)', () => { red.set(!red.group.visible); draw(); }), gap = document.createElement('i'); nav.append(gap);
  btn('−', () => zoom(1 / 1.5), 'Zoom out'); btn('+', () => zoom(1.5), 'Zoom in'); btn('Where am I', () => { const m = me(); setFloor(m.floor); v.x = m.x; v.y = m.y; draw(); }); btn('Close', () => close(), 'Esc or M');
  const plan = f => f === 'G' ? 1 : f, roomIn = (x, y, f) => rooms.find(r => r.floor === plan(f) && inPoly(r.poly, x, y));
  function fit(f) { // the whole house, or the whole estate
    let [x0, y0, x1, y1] = f === 'G' ? cover : [1e9, 1e9, -1e9, -1e9]; if (f !== 'G') for (const r of rooms) if (r.floor === f) for (const [x, y] of r.poly) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    v = { x: (x0 + x1) / 2, y: (y0 + y1) / 2, s: Math.min(W / (x1 - x0), H / (y1 - y0)) * .94 };
  }
  function setFloor(f, whole) { const was = floor; floor = f; fb.forEach((b, i) => { b.classList.toggle('on', FL[i][0] === f); b.setAttribute('aria-pressed', FL[i][0] === f); }); if (whole && (f === 'G' || was === 'G')) fit(f); hover = null; draw(); }
  const seen = q => (q.get ? q.get() : q.on) !== false;
  const line = r => { c0.beginPath(); r.poly.forEach((p, i) => i ? c0.lineTo(...p) : c0.moveTo(...p)); c0.closePath(); }; let c0 = c;
  function paint(ctx, w, h, q, f, here, big) { // everything both maps share
    c0 = ctx; const s = q.s, m = me(), info = { big, floor: plan(f) }; ctx.save(); ctx.translate(w / 2, h / 2); ctx.scale(s, -s); ctx.translate(-q.x, -q.y);
    if (img) { ctx.save(); ctx.scale(1, -1); ctx.globalAlpha = big && f !== 'G' ? .45 : .8; ctx.drawImage(img, cover[0], -cover[3], cover[2] - cover[0], cover[3] - cover[1]); ctx.restore(); }
    const run = u => { for (const l of layers) if (!!l.under === u && seen(l)) { ctx.save(); l.draw(ctx, s, info); ctx.restore(); } }; run(true);
    for (const r of rooms) if (r.floor === plan(f)) { line(r); ctx.fillStyle = r === here ? '#d9b36a' : big && r === hover?.r ? '#f3dfae' : fill(r) || '#e6e2d4'; ctx.fill(); ctx.strokeStyle = '#22251f'; ctx.lineWidth = 1.6 / s; ctx.stroke(); }
    run(false); red?.map(ctx, plan(f), s);
    for (const k of marks) if (!k.floor || f === 'G' || k.floor === f) { ctx.beginPath(); ctx.arc(k.x, k.y, (big ? 9 : 6) / s, 0, 7); ctx.fillStyle = k.colour || '#2f7fd0'; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 2 / s; ctx.stroke(); if (big && k.icon) { ctx.save(); ctx.translate(k.x, k.y); ctx.scale(1 / s, -1 / s); ctx.fillStyle = '#fff'; ctx.font = '600 11px sans-serif'; ctx.textAlign = 'center'; ctx.fillText(k.icon, 0, 4); ctx.restore(); } }
    const g = big ? 1.25 : 1; ctx.save(); ctx.translate(m.x, m.y); ctx.rotate(m.yaw); ctx.globalAlpha = big && f !== 'G' && m.floor !== 'G' && m.floor !== f ? .45 : 1; ctx.beginPath(); ctx.moveTo(0, 14 * g / s); ctx.lineTo(8 * g / s, -9 * g / s); ctx.lineTo(-8 * g / s, -9 * g / s); ctx.closePath(); ctx.fillStyle = '#d8402f'; ctx.fill(); if (big) { ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.5 / s; ctx.stroke(); } ctx.restore(); ctx.restore(); furniture(ctx, w, h, s, big ? 1 : 1.5);
  }
  // Room labels: the floor plan's code, and under it, smaller and in brackets, the room's name. A label stays inside its room, upright or turned on its side, and
  // clear of every other label and of `taken` ([x, y, w, h] on screen). The room you are in comes first, and if nothing fits in it, its code stands under the arrow. Too little space: first smaller, then without the name, then without the wing's letters.
  const GRID = [0, -.5, .5, -.25, .25, -.375, .375, -.125, .125], widths = new Map(), wide = (g, t, px) => { let w = widths.get(t); if (!w) { g.font = '600 100px sans-serif'; widths.set(t, w = g.measureText(t).width / 100); } return w * px; };
  const placed = /* the labels of the last drawing, for tests */ { big: {}, small: {} }, over = (l, o, w, h, t) => l < t[0] + t[2] && l + w > t[0] && o < t[1] + t[3] && o + h > t[1];
  function labels(g, list, at, s, W, H, sizes, taken, here, arrow) {
    if (arrow) taken.push([arrow[0] - 17, arrow[1] - 17, 34, 34]);
    const put = [], hits = (...b) => taken.some(t => over(...b, t));
    for (const q of [...list].sort((a, b) => (b === here) - (a === here) || b.area - a.area)) {
      const X = q.poly.map(p => p[0]), Y = q.poly.map(p => p[1]), x0 = Math.min(...X), x1 = Math.max(...X), y0 = Math.min(...Y), y1 = Math.max(...Y), [a, b] = at(x0, y1), [d, e] = at(x1, y0); if (d < 0 || a > W || e < 0 || b > H) continue;
      const n = nameOf(q), cut = q.code.replace(/^[A-Z]+-/, ''), m = n.split(' '), k = Math.ceil(m.length / 2), texts = [...(n ? [[q.code, `(${n})`], ...(m[1] ? [[q.code, '(' + m.slice(0, k).join(' '), m.slice(k).join(' ') + ')']] : [])] : [])], tries = [];
      for (const set of [texts, [[q.code]], [[cut]]]) for (const px of sizes) for (const turn of [false, true]) for (const t of set) tries.push([t, px, turn]);
      const spots = []; for (let i = 0; i <= 10; i++) for (let j = 0; j <= 10; j++) spots.push([x0 + (x1 - x0) * i / 10, y0 + (y1 - y0) * j / 10]); const mx = (x0 + x1) / 2, my = (y0 + y1) / 2; spots.sort((u, w) => Math.hypot(u[0] - mx, u[1] - my) - Math.hypot(w[0] - mx, w[1] - my));
      search: for (const [t, px, turn] of tries) {
        let w = Math.max(...t.map((r, i) => wide(g, r, i ? px * .85 : px))) + 5, h = px * (1.15 * t.length + .1); if (turn) [w, h] = [h, w]; if (w > d - a || h > e - b) continue;
        for (const p of spots) { const [x, y] = at(...p), l = x - w / 2, o = y - h / 2; if (l < 0 || o < 0 || l + w > W || o + h > H || hits(l, o, w, h) || !GRID.every(i => GRID.every(j => inPoly(q.poly, p[0] + i * w / s, p[1] + j * h / s)))) continue;
          taken.push([l, o, w, h]); put.push({ code: q.code, text: t, box: [l, o, w, h] }); g.save(); g.translate(x, y); if (turn) g.rotate(-Math.PI / 2); g.textAlign = 'center'; g.fillStyle = '#22251f';
          t.forEach((r, i) => { g.font = i ? `${px * .85}px sans-serif` : `600 ${px}px sans-serif`; g.fillText(r, 0, px * (.36 + 1.15 * (i - (t.length - 1) / 2))); }); g.restore(); break search; }
      }
      if (q === here && arrow && put.at(-1)?.code !== q.code) { const px = sizes[0], w = wide(g, q.code, px) + 8, h = px * 1.3, l = clamp(arrow[0] - w / 2, 0, W - w), o = arrow[1] + 18 + h > H ? arrow[1] - 18 - h : arrow[1] + 18; if (l < arrow[0] && l + w > arrow[0] && o > 0) { taken.push([l, o, w, h]); put.push({ code: q.code, text: [q.code], box: [l, o, w, h] }); g.save(); g.fillStyle = '#f3dfae'; g.fillRect(l, o, w, h); g.fillStyle = '#22251f'; g.font = `600 ${px}px sans-serif`; g.textAlign = 'center'; g.fillText(q.code, l + w / 2, o + px); g.restore(); } }
    }
    (g === c ? placed.big : placed.small).labels = put;
  }
  function wings(g, f, at, s, W, H, px, taken) { // the names of the wings, on open ground as near to the middle of each as there is space; from far off, across the rooms
    const by = new Map(), rects = [], put = []; for (const r of rooms) if (r.floor === f) { const X = r.poly.map(p => p[0]), Y = r.poly.map(p => p[1]), [a, b] = at(Math.min(...X), Math.max(...Y)), [d, e] = at(Math.max(...X), Math.min(...Y)), n = wing(r), q = by.get(n) || by.set(n, { a: 0, x: 0, y: 0, b: [1e9, 1e9, -1e9, -1e9] }).get(n); rects.push([a, b, d - a, e - b]); const c = at(...r.c); q.a += r.area; q.x += r.area * c[0]; q.y += r.area * c[1]; q.b = [Math.min(q.b[0], a), Math.min(q.b[1], b), Math.max(q.b[2], d), Math.max(q.b[3], e)]; }
    g.save(); g.font = `600 ${px}px Georgia,serif`; g.textAlign = 'center'; g.lineWidth = px / 3; g.lineJoin = 'round'; g.strokeStyle = 'rgba(20,23,20,.85)'; g.fillStyle = '#fff';
    for (const [n, q] of [...by].sort((u, w) => w[1].a - u[1].a)) {
      const w = g.measureText(n).width + 6, h = px * 1.4, x = q.x / q.a, y = q.y / q.a, spots = [], bad = (X, Y) => X < w / 2 || Y < h / 2 || X > W - w / 2 || Y > H - h / 2 || taken.some(t => over(X - w / 2, Y - h / 2, w, h, t)), x0 = q.b[0] - w / 2 - 4, x1 = q.b[2] + w / 2 + 4, y0 = q.b[1] - h / 2 - 4, y1 = q.b[3] + h / 2 + 4;
      for (let i = 0; i <= 24; i++) for (let j = 0; j <= 24; j++) spots.push([x0 + (x1 - x0) * i / 24, y0 + (y1 - y0) * j / 24]); spots.sort((u, v) => Math.hypot(u[0] - x, u[1] - y) - Math.hypot(v[0] - x, v[1] - y));
      const p = spots.find(([X, Y]) => !bad(X, Y) && !rects.some(t => over(X - w / 2, Y - h / 2, w, h, t))) || (s < 5 && !bad(x, y) ? [x, y] : null); if (!p || s < 1.5) continue; // the whole estate: the house is a speck
      const b = [p[0] - w / 2, p[1] - h / 2, w, h]; taken.push(b); put.push({ name: n, box: b }); g.strokeText(n, p[0], p[1] + px * .36); g.fillText(n, p[0], p[1] + px * .36);
    }
    g.restore(); (g === c ? placed.big : placed.small).wings = put;
  }
  function furniture(g, w, h, s, k) { // scale bar and true north; k: size
    let u = 1; for (const q of [1, 2, 5, 10, 20, 50, 100, 200, 500]) if (q * s < 160) u = q; g.save(); g.font = `${11 * k}px sans-serif`; g.fillStyle = 'rgba(20,23,20,.8)'; g.fillRect(8 * k, h - 32 * k, u * s + 20 * k, 26 * k); g.fillStyle = '#fff'; g.fillRect(18 * k, h - 13 * k, u * s, 2 * k); g.textAlign = 'left'; g.fillText(u + ' m', 18 * k, h - 18 * k);
    g.translate(24 * k, 24 * k); g.fillStyle = 'rgba(20,23,20,.8)'; g.beginPath(); g.arc(0, 0, 18 * k, 0, 7); g.fill(); g.rotate(Math.atan2(north[0], north[1])); g.fillStyle = '#fff'; g.beginPath(); g.moveTo(0, -16 * k); g.lineTo(5 * k, -4 * k); g.lineTo(-5 * k, -4 * k); g.fill(); g.textAlign = 'center'; g.fillText('N', 0, 9 * k); g.restore();
  }
  function draw() {
    if (root.hidden) return; const d = Math.min(devicePixelRatio || 1, 2), r = cv.getBoundingClientRect(); W = r.width; H = r.height; if (cv.width !== Math.round(W * d)) cv.width = Math.round(W * d); if (cv.height !== Math.round(H * d)) cv.height = Math.round(H * d);
    c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, W, H); const m = me(); paint(c, W, H, v, floor, m.floor === floor ? m.room : null, true);
    const taken = [[0, 0, 46, 46], [0, H - 36, 190, 36]], mine = m.floor === floor; labels(c, rooms.filter(q => q.floor === plan(floor)), to, v.s, W, H, [12, 10.5, 9], taken, mine ? m.room : null, mine || m.floor === 'G' ? to(m.x, m.y) : null); wings(c, plan(floor), to, v.s, W, H, 14, taken);
    redB.classList.toggle('on', red.group.visible); redB.disabled = !red.list.length; for (const l of layers) if (l.b) l.b.classList.toggle('on', seen(l));
  }
  const to = (x, y) => [(x - v.x) * v.s + W / 2, H / 2 - (y - v.y) * v.s], from = (a, b) => [(a - W / 2) / v.s + v.x, (H / 2 - b) / v.s + v.y];
  function zoom(k, a = W / 2, b = H / 2) { const [x, y] = from(a, b); v.s = clamp(v.s * k, .15, 90); v.x = x - (a - W / 2) / v.s; v.y = y + (b - H / 2) / v.s; keep(); draw(); }
  const keep = () => { v.x = clamp(v.x, cover[0] - 1000, cover[2] + 1000); v.y = clamp(v.y, cover[1] - 1000, cover[3] + 1000); };
  const spotAt = (a, b) => { const k = marks.find(k => { if (k.floor && floor !== 'G' && k.floor !== floor) return false; const [x, y] = to(k.x, k.y); return Math.hypot(x - a, y - b) < 11; }), [x, y] = from(a, b); return { k, x, y, r: k ? null : roomIn(x, y, floor) }; };
  function point(a, b) { // say where a click would lead
    hover = spotAt(a, b); const { k, r } = hover, where = travel.where(hover.x, hover.y, plan(floor)); tip.hidden = false; tip.textContent = ''; const t = document.createElement('div'), s = document.createElement('small'); t.textContent = k ? k.title : r ? r.code : where.title; s.textContent = k ? 'Click to open' : r ? `${nameOf(r) ? `(${nameOf(r)}) · ` : ''}${wing(r)}, level ${r.floor}` : where.note; tip.append(t, s); if (a > W - 190) { tip.style.left = 'auto'; tip.style.right = W - a + 12 + 'px'; } else { tip.style.right = 'auto'; tip.style.left = a + 14 + 'px'; } tip.style.top = clamp(cv.offsetTop + b + 14, 0, cv.offsetTop + H - 50) + 'px'; draw();
  }
  const P = new Map(); let far = 0; const at = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.onpointerdown = e => { if (e.button) return; if (!P.size) far = 0; P.set(e.pointerId, at(e)); if (P.size > 1) far = 99; try { cv.setPointerCapture(e.pointerId); } catch { /* synthetic pointer */ } };
  cv.onpointermove = e => { const q = at(e), o = P.get(e.pointerId); if (!o) return point(...q); const two = [...P.entries()].find(([i]) => i !== e.pointerId)?.[1]; P.set(e.pointerId, q);
    if (two) { const d0 = Math.hypot(o[0] - two[0], o[1] - two[1]), d1 = Math.hypot(q[0] - two[0], q[1] - two[1]); if (d0 > 5) zoom(d1 / d0, (q[0] + two[0]) / 2, (q[1] + two[1]) / 2); return; }
    far += Math.hypot(q[0] - o[0], q[1] - o[1]); if (far > 5) { v.x -= (q[0] - o[0]) / v.s; v.y += (q[1] - o[1]) / v.s; keep(); tip.hidden = true; draw(); } };
  cv.onpointerup = e => { if (!P.delete(e.pointerId) || P.size || far > 5) return; const h = spotAt(...at(e)); if (h.k) { close(); h.k.open?.(); return; } if (travel(h.x, h.y, plan(floor), h.r)) close(); else { tip.hidden = false; tip.textContent = 'There is nowhere to stand near that spot.'; } };
  cv.onpointercancel = e => P.delete(e.pointerId); cv.onpointerleave = () => { if (!P.size) { tip.hidden = true; hover = null; draw(); } };
  cv.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(-clamp(e.deltaY, -300, 300) * .0022), ...at(e)); }, { passive: false }); root.addEventListener('pointerdown', e => { if (e.target === root) { close(); e.preventDefault(); } });
  addEventListener('keydown', e => { if (root.hidden || e.metaKey || e.ctrlKey || e.altKey) return; e.stopImmediatePropagation(); const k = e.key, i = { 1: 0, 2: 1, 3: 2, 0: 3 }[k], n = 60 / v.s; // the view behind gets no keys while the map is open
    if (k === 'Escape' || e.code === 'KeyM') { e.preventDefault(); close(); } else if (k === '+' || k === '=') zoom(1.3); else if (k === '-') zoom(1 / 1.3); else if (i >= 0) setFloor(FL[i][0], true); else if (/^Arrow/.test(k)) { e.preventDefault(); v.x += k === 'ArrowLeft' ? -n : k === 'ArrowRight' ? n : 0; v.y += k === 'ArrowDown' ? -n : k === 'ArrowUp' ? n : 0; keep(); draw(); } }, true);
  addEventListener('resize', draw);
  function open(x, y) { const m = me(); closing(); root.hidden = false; const r = cv.getBoundingClientRect(); W = r.width; H = r.height; const near = Math.hypot((x ?? m.x) + 35, (y ?? m.y) - 30) < 130; setFloor(m.floor === 'G' && near ? 'G' : m.floor); fit(m.floor); if (m.floor !== 'G' || near) v = { x: x ?? m.x, y: y ?? m.y, s: m.floor === 'G' ? Math.max(4, v.s) : Math.max(13, v.s) }; tip.hidden = true; draw(); cv.focus({ preventScroll: true }); }
  function close() { root.hidden = true; P.clear(); hover = null; small.focus?.({ preventScroll: true }); small.blur(); }
  // ---------- the small one
  let hb = [1e9, 1e9, -1e9, -1e9]; for (const r of rooms) for (const [x, y] of r.poly) hb = [Math.min(hb[0], x), Math.min(hb[1], y), Math.max(hb[2], x), Math.max(hb[3], y)];
  const sv = () => { // indoors: close round you. Outdoors: you and the whole house together, unless you are far off
    const m = me(), l = m.room ? null : layers.find(l => l.view && seen(l))?.view(); if (l) return l; if (m.room) return { x: m.x, y: m.y, s: 11 };
    const x0 = Math.min(hb[0], m.x), x1 = Math.max(hb[2], m.x), y0 = Math.min(hb[1], m.y), y1 = Math.max(hb[3], m.y), s = Math.min(small.width / (x1 - x0), small.height / (y1 - y0)) * .88; return s < .6 ? { x: m.x, y: m.y, s: .42 } : { x: (x0 + x1) / 2, y: (y0 + y1) / 2, s };
  };
  const sAt = e => { const r = small.getBoundingClientRect(), q = sv(), k = small.width / r.width; return [((e.clientX - r.left) * k - small.width / 2) / q.s + q.x, (small.height / 2 - (e.clientY - r.top) * k) / q.s + q.y]; };
  small.tabIndex = 0; small.setAttribute('role', 'button'); small.setAttribute('aria-label', 'Map. Click a place to go there'); const exp = document.createElement('button'); exp.id = 'mapBig'; exp.textContent = '⤢'; exp.title = 'Large map (M)'; exp.setAttribute('aria-label', 'Open the large map'); exp.onclick = () => { exp.blur(); open(); }; small.after(exp);
  const shownFloor = () => { const m = me(); return m.floor === 'G' ? m.near : m.floor; };
  small.onclick = e => { const [x, y] = sAt(e), f = shownFloor(); small.blur(); if (!travel(x, y, f, roomIn(x, y, f))) small.title = 'There is nowhere to stand near that spot'; }; small.onkeydown = e => { if (e.key === 'Enter') open(); };
  small.onmousemove = e => { const f = shownFloor(), [x, y] = sAt(e), r = roomIn(x, y, f); small.title = r ? `Go to ${r.code}${nameOf(r) ? ` (${nameOf(r)})` : ''}, ${wing(r)}, level ${f}` : 'Go here'; };
  const api = { open, close, draw, travel, isOpen: () => !root.hidden, layer: l => { layers.push(l); if (l.label) { l.b = btn(l.label, () => { if (l.set) l.set(!seen(l)); else l.on = !seen(l); draw(); }); nav.insertBefore(l.b, gap); } draw(); return l; }, mark: k => { marks.push(k); draw(); return k; }, marks, layers,
    screen: (x, y) => { const r = cv.getBoundingClientRect(), [a, b] = to(x, y); return [r.left + a, r.top + b]; }, floor: () => floor, placed, view: () => ({ ...v }),
    small() { const m = me(), q = sv(), w = small.width, h = small.height; sc.clearRect(0, 0, w, h); paint(sc, w, h, q, m.floor === 'G' ? m.near : m.floor, m.room, false); const at = (x, y) => [(x - q.x) * q.s + w / 2, h / 2 - (y - q.y) * q.s], f = m.floor === 'G' ? m.near : m.floor, taken = [[0, 0, 66, 66], [0, h - 52, 200, 52], [w - 66, 0, 66, 40]]; /* corners: north, scale, the button */ placed.small.wings = []; if (m.room) labels(sc, rooms.filter(r => r.floor === m.floor), at, q.s, w, h, [17, 15], taken, m.room, at(m.x, m.y)); else { placed.small.labels = []; const [a, b] = at(m.x, m.y); taken.push([a - 17, b - 17, 34, 34]); wings(sc, f, at, q.s, w, h, 18, taken); }
    } };
  return api;
}
