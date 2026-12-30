// Player body and collision. Nothing here knows this particular house: it works on colliders, doors, trunks and a height function.
// Walk: an upright capsule that floats STEP above the feet (so risers and thresholds pass under it) and is held up by downward probes.
// Fly and orbit: a sphere round the camera. Every move is cut into pieces shorter than the body radius; each piece is pushed clear of
// whatever it touches, then checked, and thrown away if it is still not clear. So no frame rate, speed or pause can tunnel.
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';
export const BODY = { r: .2, eye: 1.65, top: 1.77, step: .42, ledge: .6, climbGround: 1 };
const V = (x, y, z) => new THREE.Vector3(x, y, z), { r: RAD, eye: EYE, top: TOP, step: STEP } = BODY, TOL = .012, BANK = .15, UP = V(0, 1, 0), DOWN = V(0, -1, 0);
const RING = [[0, 0], ...Array.from({ length: 8 }, (_, i) => [Math.cos(i * Math.PI / 4) * .15, Math.sin(i * Math.PI / 4) * .15])];
export const DIRS = Array.from({ length: 16 }, (_, i) => V(Math.cos(i * Math.PI / 8), 0, Math.sin(i * Math.PI / 8)));

export function makeWorld({ groundZ, inFoot, indoors, inRoom = () => false, bounds }) { // ground functions take plan x, y
  const colliders = [], doors = [], trunks = new Map(), W = { colliders, doors, cut: 1e4 };
  // The lawn counts as ground except over the building's footprint, and except for a body inside a room that lies under it (a tunnel): there the
  // earth neither refuses the body nor lifts it. Within a step of the feet it is always ground, so a walker on the lawn above stays on the lawn.
  const buried = (x, z, y) => groundZ(x, -z) > y + STEP + .06 && inRoom(x, -z, y + 1); // y = feet
  const ground = (x, z, y) => inFoot(x, -z) || buried(x, z, y) ? -1e3 : groundZ(x, -z);
  const rise = (x, z) => inFoot(x, -z) ? STEP + .06 : BODY.climbGround; // from a floor indoors, outside ground is a step like any other; the big allowance is for slopes
  const base = (x, z, y) => { const g = groundZ(x, -z); return inFoot(x, -z) ? g - 4 : g > y && inRoom(x, -z, y) ? -1e3 : g; }; // y = the sphere's middle. It may go below the lawn only in the footprint or in a room
  // ---------- what is solid
  W.add = (geometry, on = () => true, clips = false) => { geometry.boundsTree = new MeshBVH(geometry); colliders.push({ geo: geometry, bvh: geometry.boundsTree, on, clips }); };
  const CELL = 8, key = (i, j) => i * 100003 + j;
  W.addTrunk = (x, z, y0, y1, r) => { const k = key(Math.floor(x / CELL), Math.floor(z / CELL)); if (!trunks.has(k)) trunks.set(k, []); trunks.get(k).push([x, z, y0, y1, r]); };
  const live = c => c.on() && !(c.clips && W.cut < -50);
  const _ray = new THREE.Ray();
  W.cast = (o, d, far, { walls = true, doors: dd = false } = {}) => { // nearest solid surface along a ray, ignoring what the slice has removed
    let best = null;
    if (walls) for (const c of colliders) {
      if (!live(c)) continue; _ray.origin.copy(o); _ray.direction.copy(d); let off = 0;
      if (c.clips && o.y > W.cut) { if (d.y >= 0) continue; off = (o.y - W.cut) / -d.y; _ray.origin.addScaledVector(d, off); }
      const lim = (best ? best.distance : far) - off; if (lim <= 0) continue;
      const h = c.bvh.raycastFirst(_ray, THREE.DoubleSide, 0, lim); if (!h || (c.clips && h.point.y > W.cut + 1e-3)) continue;
      best = { distance: h.distance + off, point: h.point, normal: h.face.normal, a: h.face.a, geo: c.geo };
    }
    if (dd) for (const l of doors) { if (!l.on()) continue; const [dx, dz] = leafDir(l), nx = -dz, nz = dx, dn = d.x * nx + d.z * nz; if (Math.abs(dn) < 1e-6) continue; const t = ((l.x - o.x) * nx + (l.z - o.z) * nz) / dn; if (t < 0 || t > (best ? best.distance : far)) continue; const p = o.clone().addScaledVector(d, t), u = (p.x - l.x) * dx + (p.z - l.z) * dz; if (u >= 0 && u <= l.w && p.y >= l.y0 && p.y <= l.y1 && p.y <= W.cut) best = { distance: t, point: p, normal: V(nx, 0, nz), door: l }; }
    return best;
  };
  // ---------- contacts between an upright segment (radius r) and the world. fn(nx, ny, nz, depth) returns a push, applied at once
  const seg = new THREE.Line3(), box = new THREE.Box3(), p1 = V(), p2 = V();
  function touch(r, fn) { // fn may move seg; returning true stops the search
    const fit = () => box.makeEmpty().expandByPoint(seg.start).expandByPoint(seg.end).expandByScalar(r); fit(); let stop = false;
    for (const c of colliders) {
      if (stop) return; if (!live(c)) continue; const y1 = seg.end.y, y0 = seg.start.y; let lift = 0;
      if (c.clips) { if (y0 - r > W.cut) continue; if (y1 > W.cut) { lift = y1 - Math.max(y0, W.cut); seg.end.y -= lift; fit(); } }
      c.bvh.shapecast({ intersectsBounds: b => b.intersectsBox(box), intersectsTriangle: t => { const d = t.closestPointToSegment(seg, p1, p2); if (d >= r || (c.clips && p1.y > W.cut + .01)) return false; stop = d < 1e-5 ? fn(0, 0, 0, r) : fn((p2.x - p1.x) / d, (p2.y - p1.y) / d, (p2.z - p1.z) / d, r - d); if (stop) return true; fit(); return false; } });
      if (lift) { seg.end.y += lift; fit(); }
    }
    if (stop) return; const x = seg.start.x, z = seg.start.z, lo = seg.start.y - r, hi = seg.end.y + r;
    for (const l of doors) { if (!l.on() || hi < l.y0 || lo > Math.min(l.y1, W.cut)) continue; const [dx, dz] = leafDir(l), u = Math.max(0, Math.min(l.w, (seg.start.x - l.x) * dx + (seg.start.z - l.z) * dz)), ex = seg.start.x - l.x - dx * u, ez = seg.start.z - l.z - dz * u, d = Math.hypot(ex, ez), R = r + l.t; if (d < R && fn(d < 1e-5 ? 0 : ex / d, 0, d < 1e-5 ? 0 : ez / d, R - d)) return; }
    const ci = Math.floor(x / CELL), cj = Math.floor(z / CELL);
    for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++) for (const [tx, tz, y0, y1, tr] of trunks.get(key(i, j)) || []) { if (hi < y0 || lo > y1) continue; const ex = seg.start.x - tx, ez = seg.start.z - tz, d = Math.hypot(ex, ez); if (d < r + tr && fn(d < 1e-5 ? 0 : ex / d, 0, d < 1e-5 ? 0 : ez / d, r + tr - d)) return; }
  }
  const leafDir = (l, a = l.a * l.s * Math.PI / 2) => { const c = Math.cos(a), s = Math.sin(a); return [l.ux * c + l.uz * s, -l.ux * s + l.uz * c]; };
  const place = (p, walk) => walk ? (seg.start.set(p.x, p.y - EYE + STEP + RAD, p.z), seg.end.set(p.x, p.y - EYE + TOP - RAD, p.z)) : (seg.start.copy(p), seg.end.copy(p));
  // tolerances are nested so that nothing one test accepts is refused by the next: standing up .6, moving 1, staying put 1.5
  W.clear = (p, walk, r = RAD, tol = TOL * 1.5) => { if (walk ? p.y - EYE < ground(p.x, p.z, p.y - EYE) - BODY.climbGround : p.y < base(p.x, p.z, p.y) + r) return false; let ok = true; place(p, walk); touch(r - tol, () => { ok = false; return true; }); return ok; };
  function resolve(p, walk, r = RAD, n = 5) { // push p (the eye) out of what it overlaps; false if it cannot be cleared
    const x = p.x, z = p.z;
    for (let i = 0; i < n; i++) {
      let hit = 0, bad = false; place(p, walk);
      touch(r, (nx, ny, nz, d) => { // a head just grazing a soffit is let be, or the edges between its triangles would hold it there
        if (walk) { if (ny < -.3 && d <= TOL) return false; const h = Math.hypot(nx, nz); if (h < .3) { if (d > TOL) bad = true; return bad; } const k = Math.min(r, d / h) / h; hit = Math.max(hit, d); for (const q of [seg.start, seg.end]) { q.x += nx * k; q.z += nz * k; } }
        else { if (!nx && !ny && !nz) return bad = true; hit = Math.max(hit, d); seg.start.x += nx * d; seg.start.y += ny * d; seg.start.z += nz * d; seg.end.copy(seg.start); }
      });
      if (bad) return false; p.x = seg.start.x; p.z = seg.start.z; if (!walk) { p.y = seg.start.y; const g = base(p.x, p.z, p.y) + r + .1; if (g > p.y) { if (g > p.y + BANK) return false; p.y = g; } } // a bank, not a slope: solid
      if (hit < TOL * .5) return true; if (Math.hypot(p.x - x, p.z - z) > .5) return false;
    }
    return W.clear(p, walk, r);
  }
  // ---------- ground under the feet: mean of a ring of probes, which turns a flight of stairs into a ramp
  const from = V();
  W.floor = (x, z, y, far = 60) => { // y = feet
    let top = -1e3; const hs = [], up = rise(x, z), under = !inFoot(x, -z) && buried(x, z, y); // asked once, for the middle of the body
    for (const [i, [a, b]] of RING.entries()) { const h = W.cast(from.set(x + a, y + STEP + RAD, z + b), DOWN, i ? STEP + RAD + .6 : far); let g = h ? h.point.y : -1e3; const e = under ? -1e3 : ground(x + a, z + b, y); if (e > g && e < y + up + .05) g = e; if (g > y + STEP + .06 && g !== e) continue; hs.push(g); if (g > top) top = g; }
    if (top < -900) { if (under) return -1e3; const e = groundZ(x, -z); return e <= y + BODY.climbGround ? e : -1e3; } // every floor here is hidden: stand on the plain ground
    let s = 0, n = 0; for (const g of hs) if (g > top - STEP) { s += g; n++; } return s / n;
  };
  // ---------- body state
  const vel = V(), safe = V(), t = V(), B = { vel, vy: 0, air: false, walk: false, safe, hasSafe: false, unstuck: 0, from: 0, still: 0, free: 0 };
  const roomy = V(); let hasRoomy = false, pent = 0; /* tries in a slightly larger pocket */ // the last place with elbow room, for a body wedged where it can no longer turn
  W.body = B; W.reset = (p, walk) => { if (roomy.distanceTo(p) > 2) hasRoomy = false; vel.set(0, 0, 0); B.vy = 0; B.air = false; B.walk = walk; if (W.clear(p, walk)) { safe.copy(p); B.hasSafe = true; } };
  function go(p, x, z, h) { // one walking piece: horizontal move, then the feet follow the ground. Changes p only if all is well
    t.set(x, p.y, z); if (!resolve(t, true)) return false; const y = p.y - EYE; if (ground(t.x, t.z, y) > y + rise(p.x, p.z)) return false; const g = W.floor(t.x, t.z, y), drop = y - g;
    if (drop > 100) return false; // nothing underneath at all
    if (!(B.free > 0) && (B.air ? Math.max(B.from, y) : y) - g > BODY.ledge && (!B.air || Math.max(B.from, y) - W.floor(p.x, p.z, y) <= BODY.ledge) && (inFoot(p.x, -p.z) || indoors(p.x, -p.z, y))) return false; // do not step off a gallery or into a stairwell
    if (W.cast(p, t.clone().sub(p).normalize(), p.distanceTo(t))) return false;
    let ny = y; if (g >= y) { ny = y + (g - y) * (1 - Math.exp(-18 * h)); if (g - y < STEP + .06) ny = Math.max(ny, g - .2); if (g - ny < .001) ny = g; if (B.air) { B.vy = 0; B.air = false; } }
    else if (drop < STEP + .06 && !B.air) ny = Math.min(g + .2, y + (g - y) * (1 - Math.exp(-18 * h)));
    else { if (!B.air) B.from = y; B.air = true; B.vy = Math.max(-18, B.vy - 9.8 * h); ny = Math.max(g, y + B.vy * h); if (ny === g) { B.vy = 0; B.air = false; } }
    t.y = ny + EYE; if (ny !== y && !W.clear(t, true, RAD, ny > y ? TOL * .6 : TOL)) { if (ny < y && B.air) { t.y = p.y; if (resolve(t, true)) { B.vy = 0; p.copy(t); return true; } } t.y = p.y; if (!W.clear(t, true, RAD, TOL * 1.2)) return false; if (g > ny + STEP - .05 && g >= W.floor(p.x, p.z, y)) return false; B.vy = 0; } // cannot rise here: only backing down is allowed
    p.copy(t); return true;
  }
  function penned(p, far) { // no way to go that far (m) in any direction without stepping off an edge
    const { air, vy, from } = B, pen = DIRS.every(d => { const q = p.clone(); for (let i = 0; i < far / .015 + 5; i++) if (!go(q, q.x + d.x * .015, q.z + d.z * .015, 1 / 120)) break; /* steps as short as a walker's first ones: longer ones jump a pinch that holds a body */ B.air = air; B.vy = vy; B.from = from; return Math.hypot(q.x - p.x, q.z - p.z) < far; }); return pen;
  }
  function wayOut(p) { // wedged even so: back to where there was room, else to the nearest place with room; only ever to one in plain sight
    const seen = q => !W.cast(p, V().copy(q).sub(p).normalize(), p.distanceTo(q), { doors: true }), y = p.y - EYE; if (hasRoomy && roomy.distanceTo(p) < 2 && seen(roomy)) return roomy;
    return W.stand(p.x, p.z, p.y - .5, { near: .25, reach: 2, drop: 2, ok: (x, z, g) => { const q = V(x, g + EYE, z); return Math.abs(g - y) < .7 && W.clear(q, true, RAD + .08) && seen(q); } });
  }
  W.walk = (p, want, dt) => { // want: wished velocity, m/s
    B.free -= dt; const x0 = p.x, z0 = p.z;
    B.walk = true; const n = Math.max(1, Math.ceil(dt * 120), Math.ceil(want.length() * dt / .06)), h = dt / n;
    for (let i = 0; i < n; i++) {
      const k = 1 - Math.exp(-11 * h); vel.x += (want.x - vel.x) * k; vel.z += (want.z - vel.z) * k; if (!want.lengthSq() && vel.lengthSq() < 1e-4) vel.set(0, 0, 0);
      const x = p.x, z = p.z, y = p.y, dx = vel.x * h, dz = vel.z * h, nx = Math.max(bounds[0], Math.min(bounds[2], x + dx)), nz = Math.max(-bounds[3], Math.min(-bounds[1], z + dz));
      if (!go(p, nx, nz, h) && (dx || dz)) { const a = Math.abs(dx) > Math.abs(dz); go(p, a ? nx : x, a ? z : nz, h) || go(p, a ? x : nx, a ? nz : z, h) || go(p, x, z, h); }
      const mx = p.x - x, mz = p.z - z; if (Math.hypot(mx, mz) < Math.hypot(dx, dz) * .12 && Math.abs(p.y - y) < 1e-4) { p.x = x; p.z = z; vel.set(0, 0, 0); } else if (dx || dz) { vel.x = mx / h; vel.z = mz / h; vel.clampLength(0, Math.max(.01, want.length(), Math.hypot(dx, dz) / h)); }
    }
    if (want.lengthSq() && Math.hypot(p.x - x0, p.z - z0) < want.length() * dt * .1) { if ((B.still += dt) > .4) { B.still = 0; if (penned(p, .3) || (penned(p, .6) && ++pent > 7)) { const q = B.free > 0 && wayOut(p); if (q) { p.copy(q); B.free = B.vy = 0; B.air = false; } else B.free = 1.5; } } } else B.still = 0; // stranded on a ledge: let the walker step down; still stuck: back to where there was room
    if (!B.air && W.clear(p, true, RAD + .08)) { roomy.copy(p); hasRoomy = true; pent = 0; }
    return W.guard(p, true);
  };
  W.fly = (p, want, dt, r = RAD) => {
    B.walk = false; B.air = false; vel.lerp(want, 1 - Math.exp(-9 * dt)); if (!want.lengthSq() && vel.lengthSq() < 1e-3) vel.set(0, 0, 0); const L = vel.length() * dt; if (L) W.sweep(p, t2.copy(p).addScaledVector(vel, dt), r); return W.guard(p, false);
  };
  const t2 = V(), t3 = V(), d3 = V();
  W.sweep = (p, to, r = RAD) => { // move a sphere from p towards `to`, sliding along what it meets; false if it had to stop
    d3.copy(to).sub(p); const L = d3.length(), n = Math.max(1, Math.ceil(L / (r * .5))); d3.divideScalar(n);
    for (let i = 0; i < n; i++) { t3.copy(p).add(d3); t3.x = Math.max(bounds[0], Math.min(bounds[2], t3.x)); t3.z = Math.max(-bounds[3], Math.min(-bounds[1], t3.z)); const g = base(t3.x, t3.z, t3.y) + r + .1; if (g > t3.y + BANK) return false; t3.y = Math.min(1500, Math.max(t3.y, g)); if (!resolve(t3, false, r) || p.distanceTo(t3) > r * .5 + .14 || W.cast(p, V().copy(t3).sub(p).normalize(), p.distanceTo(t3), { doors: true })) return false; p.copy(t3); W.trace?.push(p.toArray()); } return true;
  };
  W.guard = (p, walk) => { // last line of defence: remember the last good place and go back to it if ever embedded or out of the world
    const lost = !(p.y > base(p.x, p.z, p.y) - 3) || (walk && p.y - EYE < ground(p.x, p.z, p.y - EYE) - BODY.climbGround - .1);
    if (!lost && W.clear(p, walk)) { safe.copy(p); B.hasSafe = true; return true; } B.unstuck++; vel.set(0, 0, 0); B.vy = 0;
    t.copy(p); if (!lost && resolve(t, walk, RAD, 8) && !W.cast(safe, t2.copy(t).sub(safe).normalize(), safe.distanceTo(t))) { p.copy(t); return false; }
    if (B.hasSafe && W.clear(safe, walk)) { p.copy(safe); return false; } const s = W.stand(safe.x, safe.z, safe.y - EYE + .3); if (s) p.copy(s); else W.onLost?.(p); return false;
  };
  // ---------- nearest clear place to stand near a point (feet somewhere below y); ok(x, z, feet) can restrict it
  W.stand = (x, z, y, { reach = 4, near = 0, drop = 60, ok = () => true } = {}) => {
    for (let r = near; r <= reach; r += .25) for (let k = 0, m = r ? Math.max(8, Math.ceil(r * 12)) : 1; k < m; k++) {
      const a = k / m * 6.2832, px = x + Math.cos(a) * r, pz = z + Math.sin(a) * r, h = W.cast(from.set(px, y, pz), DOWN, drop), e = ground(px, pz, y), g = Math.max(h ? h.point.y : -1e3, e <= y + 1.2 ? e : -1e3); if (g < -900 || !ok(px, pz, g)) continue;
      const f = W.floor(px, pz, g), q = V(px, f + EYE, pz); if (Math.abs(f - g) < STEP && W.clear(q, true)) return q;
    }
    return null;
  };
  // ---------- doors: open away from whoever comes near, stop or push at a body, never squeeze it
  W.addDoor = l => doors.push(Object.assign(l, { a: 0, s: 1, on: l.on || (() => true), t: .03 }));
  W.moveDoors = (p, dt, active, snap) => {
    let moved = false; const sp = Math.hypot(vel.x, vel.z);
    for (const l of doors) {
      const dx = p.x - l.x, dz = p.z - l.z; if (l.a === 0 && dx * dx + dz * dz > 25) continue; const u = dx * l.ux + dz * l.uz, n = dx * -l.uz + dz * l.ux, m = l.a > .02 ? .5 : 0, near = active && p.y > l.y0 - .3 && p.y < l.y1 + 1 && u > -.75 - m && u < l.w + .75 + m && Math.abs(n) < 1.7 + m + sp * .22; const want = near ? 1 : 0;
      if (l.a < .02 && near) l.s = l.swing || (n > 0 ? 1 : -1); // n > 0 is the side local +Z points to; a positive turn takes the leaf to -Z
      if (Math.abs(want - l.a) < 1e-4) continue; const a0 = l.a, full = Math.PI / 2; let a = snap ? want : l.a + Math.sign(want - l.a) * Math.min(Math.abs(want - l.a), dt * (want ? 2.6 : 1.5)); const k = Math.max(1, Math.ceil(Math.abs(a - a0) * full / .04));
      for (let i = 1; i <= k; i++) { const was = l.a; l.a = a0 + (a - a0) * i / k; if (!l.on() || dx * dx + dz * dz > (l.w + 1) ** 2 || !active || W.clear(p, B.walk)) continue; t2.copy(p); if (resolve(t2, B.walk) && !W.cast(p, d3.copy(t2).sub(p).normalize(), p.distanceTo(t2))) p.copy(t2); else { l.a = was; break; } }
      if (snap && want && l.a !== a && !l.swing && !l.retry) { l.a = 0; l.s = -l.s; l.retry = true; W.moveDoors(p, 0, active, true); l.retry = false; } // arriving in a doorway: use the side with room
      if (l.a !== a0 || snap) { l.move?.(l.a * l.s * full); moved = true; }
    }
    return moved;
  };
  return W;
}
