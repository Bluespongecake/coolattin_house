"""General vertical floor alignment: per-wing similarity registration, exterior wall plumbing, and stacked opening snapping."""
import math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import transform as shp_transform

REF_FLOOR = {'MainHouse': 2, 'EastWing': 1, 'WestWing': 1, 'MiddleYard': 1, 'OuterYard': 1}
FLOOR_ORDER = {'MainHouse': (2, 1, 3), 'EastWing': (1, 2), 'WestWing': (1, 2, 3), 'MiddleYard': (1, 2), 'OuterYard': (1, 2)}


def _polys(g):
    return [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area > .004]


def _fill_small_holes(g, min_hole=40.0):
    out = []
    for p in _polys(g):
        holes = [h for h in p.interiors if Polygon(h).area >= min_hole]
        out.append(Polygon(p.exterior, holes))
    return unary_union(out) if out else Polygon()


def _ext_segs(fo_wing, fo_whole, min_len=0.35):
    """Exterior boundary segments of fo_wing that lie on the whole-floor exterior perimeter."""
    whole_b = fo_whole.boundary.buffer(0.08)
    segs = []
    for p in _polys(fo_wing):
        for r in [p.exterior] + list(p.interiors):
            coords = list(r.coords)
            for a, b in zip(coords[:-1], coords[1:]):
                p0, p1 = np.array(a, float), np.array(b, float)
                L = float(np.hypot(*(p1 - p0)))
                if L < min_len:
                    continue
                mid = (p0 + p1) / 2.0
                if not whole_b.contains(Point(mid)):
                    continue
                u = (p1 - p0) / L
                n = np.array([u[1], -u[0]])
                if p.contains(Point(mid + n * 0.05)):
                    n = -n
                segs.append((p0, p1, L, u, n))
    return segs


def _sample_segs(segs, step=0.25):
    pts, norms = [], []
    for p0, p1, L, u, n in segs:
        k = max(1, int(round(L / step)))
        for j in range(k):
            t = (j + 0.5) / k
            pts.append(p0 + (p1 - p0) * t)
            norms.append(n)
    return (np.array(pts) if pts else np.zeros((0, 2)),
            np.array(norms) if norms else np.zeros((0, 2)))


def _match_pts(pts, p_norms, ref_segs, max_dist=0.8):
    dists, midx, ref_pts = [], [], []
    for idx, (pt, pn) in enumerate(zip(pts, p_norms)):
        best_d = 1e9
        best_q = None
        for p0, p1, L, u, rn in ref_segs:
            if float(pn @ rn) < 0.85:
                continue
            t = float(np.clip((pt - p0) @ u, 0.0, L))
            q = p0 + u * t
            d = float(np.hypot(*(pt - q)))
            if d < best_d:
                best_d = d
                best_q = q
        if best_d <= max_dist:
            dists.append(best_d)
            midx.append(idx)
            ref_pts.append(best_q)
    return (np.array(dists), np.array(midx, dtype=int),
            np.array(ref_pts) if ref_pts else np.zeros((0, 2)))


def _fit_similarity(src_pts, src_n, ref_segs, iters=20):
    P = src_pts.copy()
    N = src_n.copy()
    s_tot, R_tot, t_tot = 1.0, np.eye(2), np.zeros(2)
    for _ in range(iters):
        d, midx, Q = _match_pts(P, N, ref_segs, max_dist=0.8)
        if len(midx) < 10:
            break
        thr = max(0.15, float(np.percentile(d, 85)))
        ok = d <= thr
        if ok.sum() < 10:
            ok = np.ones(len(d), dtype=bool)
        X, Y = P[midx[ok]], Q[ok]
        mx, my = X.mean(axis=0), Y.mean(axis=0)
        Xc, Yc = X - mx, Y - my
        U, _, Vt = np.linalg.svd(Xc.T @ Yc)
        R = Vt.T @ U.T
        if np.linalg.det(R) < 0:
            Vt[-1, :] *= -1
            R = Vt.T @ U.T
        denom = float(np.sum(Xc * Xc))
        s = float(np.sum(Yc * (Xc @ R.T)) / denom) if denom > 1e-9 else 1.0
        t = my - s * (R @ mx)
        P = s * (P @ R.T) + t
        N = N @ R.T
        s_tot *= s
        R_tot = R @ R_tot
        t_tot = s * (R @ t_tot) + t
    d_final, _, _ = _match_pts(P, N, ref_segs, max_dist=0.8)
    return s_tot, R_tot, t_tot, (float(np.median(d_final)) if len(d_final) else 1e9)


def _identity_xform(s, R, t):
    return s == 1.0 and np.allclose(R, np.eye(2)) and np.allclose(t, 0.0)


def apply_similarity(g, xform):
    s, R, t = xform
    if g is None or g.is_empty or _identity_xform(s, R, t):
        return g
    return _apply_geom(g, s, R, t)


def _xform_coords(coords, s, R, t):
    """Element-by-element similarity transform that preserves exact LinearRing closure across BLAS/platforms."""
    a = np.asarray(coords, dtype=float)
    r00, r01 = float(R[0, 0]), float(R[0, 1])
    r10, r11 = float(R[1, 0]), float(R[1, 1])
    tx, ty = float(t[0]), float(t[1])
    sf = float(s)
    out = np.empty_like(a, dtype=float)
    out[:, 0] = sf * (r00 * a[:, 0] + r01 * a[:, 1]) + tx
    out[:, 1] = sf * (r10 * a[:, 0] + r11 * a[:, 1]) + ty
    if len(a) >= 4 and a[0, 0] == a[-1, 0] and a[0, 1] == a[-1, 1]:
        out[-1, 0] = out[0, 0]
        out[-1, 1] = out[0, 1]
    return out


def _apply_geom(g, s, R, t):
    if g.is_empty:
        return g
    def fn(coords):
        return _xform_coords(coords, s, R, t)
    return shp_transform(g, fn).buffer(0)


def apply_stair_xforms(ST, HOLES, EL, XFORMS, ring, hol):
    """Move stair flights, well holes, and landing slabs with the same per-floor similarity as FOOT/WALL."""
    def pt(p, s, R, t):
        q = s * (R @ np.array(p, float)) + t
        return [float(q[0]), float(q[1])]
    for st in ST:
        if st['wing'] == 'EastWing' and st['floor'] == 2 and st['name'].startswith('MH-ST004'):
            continue  # link-well stack shares the L1 EW-L1003 hall stair shaft; keep stacked to preserve >=2.0 m headroom
        xf = XFORMS.get((st['wing'], st['floor']))
        if not xf or _identity_xform(*xf):
            continue
        s, R, t = xf
        st['a'] = pt(st['a'], s, R, t)
        st['b'] = pt(st['b'], s, R, t)
        st['width'] = float(st['width']) * s
    from shapely.geometry import box as _box
    for key, g in list(HOLES.items()):
        xf = XFORMS.get(key)
        if not xf or _identity_xform(*xf):
            continue
        HOLES[key] = apply_similarity(g, xf)
    if ('EastWing', 2) in HOLES:
        HOLES[('EastWing', 2)] = HOLES[('EastWing', 2)].union(_box(4.95, 23.9, 8.36, 25.0))
    for e in EL:
        if e.get('kind') != 'Stairs' or not isinstance(e.get('floor'), int):
            continue
        if e['wing'] == 'EastWing' and e['floor'] == 2 and (e.get('name') or '').startswith('MH-ST004'):
            continue  # keep link-well stack landings aligned with MH-ST004 flights and L1 EW-L1003 shaft
        xf = XFORMS.get((e['wing'], e['floor']))
        if not xf or _identity_xform(*xf):
            continue
        g = apply_similarity(Polygon(e['ext'], e['holes']).buffer(0), xf)
        ps = _polys(g)
        if len(ps) == 1:
            e['ext'] = ring(ps[0])
            e['holes'] = hol(ps[0])


def _apply_op(o, s, R, t):
    q = np.array(o['quad'], float)
    q2 = _xform_coords(q, s, R, t)
    c2 = s * (R @ np.array(o['c'], float)) + t
    u2 = R @ np.array(o['u'], float)
    u2 = u2 / max(1e-9, float(np.hypot(*u2)))
    out = np.array(o['out'], float)
    if np.any(out):
        out2 = R @ out
        out2 = out2 / max(1e-9, float(np.hypot(*out2)))
    else:
        out2 = out
    return dict(o, quad=q2.tolist(), c=c2.tolist(), u=u2.tolist(), out=out2.tolist(), w=float(o['w']) * s)


def _apply_room(rm, s, R, t):
    def xring(ring):
        a = np.array(ring, float)
        return _xform_coords(a, s, R, t).tolist()
    return dict(rm, poly=xring(rm['poly']), holes=[xring(h) for h in rm['holes']])


def align_wing_floors(FOOT, WALL, PL, reg, LV, tol_plumb=0.35):
    """Register upper/non-ref floors per wing to their reference floor and plumb thin exterior wall drift.

    Mutates FOOT[i] and WALL[i] in place, and returns per-(wing, floor) transforms so ops/rooms
    in each wing are transformed consistently without disturbing neighboring wings.
    """
    # Build whole-floor filled footprints (including OuterYard L2 reconstructed from WALL[2])
    oy2_rg = reg(2)['OuterYard']
    oy2_fo = unary_union([Polygon(p.exterior) for p in _polys(
        WALL[2].intersection(oy2_rg).buffer(.8, join_style=2).buffer(-.8, join_style=2)) if p.area > 8])
    FW = {i: _fill_small_holes(FOOT[i]) for i in (1, 2, 3)}
    FW[2] = unary_union([FW[2], oy2_fo])

    # Snapshot original FOOT/WALL so all wing fits read consistent reference geometry
    FOOT0 = {i: FOOT[i] for i in (1, 2, 3)}
    WALL0 = {i: WALL[i] for i in (1, 2, 3)}
    XFORMS = {}  # (w, i) -> (s, R, t)

    for w in LV:
        f_ref = REF_FLOOR[w]
        rg_r = reg(f_ref)[w]
        fo_r = _fill_small_holes(FOOT0[f_ref].intersection(rg_r))
        s_r = _ext_segs(fo_r, FW[f_ref])

        for i in LV[w]:
            if i == f_ref:
                XFORMS[(w, i)] = (1.0, np.eye(2), np.zeros(2))
                continue
            rg_u = reg(i)[w]
            fo_u_raw = oy2_fo if (w == 'OuterYard' and i == 2) else FOOT0[i].intersection(rg_u)
            fo_u_fill = _fill_small_holes(fo_u_raw)
            s_u = _ext_segs(fo_u_fill, FW[i])
            pts, pnorm = _sample_segs(s_u, step=0.25)
            d_raw, _, _ = _match_pts(pts, pnorm, s_r, max_dist=0.8)
            raw_med = float(np.median(d_raw)) if len(d_raw) else 0.0

            s, R, t, sim_med = _fit_similarity(pts, pnorm, s_r, iters=20)
            # Apply similarity transform only when it genuinely improves registration (>= 1 cm)
            if (sim_med < raw_med - 0.01) and (0.97 <= s <= 1.03):
                ang = abs(math.degrees(math.atan2(R[1, 0], R[0, 0])))
                c0 = pts.mean(axis=0)
                dc = float(np.hypot(*(s * (R @ c0) + t - c0)))
                if ang <= 2.0 and dc <= 0.5:
                    XFORMS[(w, i)] = (s, R, t)
                else:
                    s, R, t = 1.0, np.eye(2), np.zeros(2)
                    XFORMS[(w, i)] = (s, R, t)
            else:
                s, R, t = 1.0, np.eye(2), np.zeros(2)
                XFORMS[(w, i)] = (s, R, t)

            # Extract padded region so shifting doesn't open gaps at inter-wing seams, then clip back to rg_u
            pad = rg_u.buffer(0.45, join_style=2)
            fo_src = oy2_fo if (w == 'OuterYard' and i == 2) else FOOT0[i].intersection(pad)
            wl_src = WALL0[i].intersection(pad)
            fo_sim = _apply_geom(fo_src, s, R, t).intersection(rg_u)
            wl_sim = _apply_geom(wl_src, s, R, t).intersection(rg_u)

            # Plumb residual local exterior wall-face drift (< tol_plumb) to fo_r
            fo_sim_fill = _fill_small_holes(fo_sim)
            over = fo_sim_fill.difference(fo_r)
            gen_over = over.buffer(-tol_plumb, join_style=2).buffer(tol_plumb + 0.05, join_style=2)
            thin_over = over.difference(gen_over)

            rec = fo_r.difference(fo_sim_fill)
            gen_rec = rec.buffer(-tol_plumb, join_style=2).buffer(tol_plumb + 0.05, join_style=2)
            thin_rec = rec.difference(gen_rec)
            # Only extend thin recesses that actually abut the exterior wall (not interior voids)
            thin_rec_wall = thin_rec.intersection(fo_sim_fill.buffer(0.12, join_style=2))

            fo_plumb = fo_sim.difference(thin_over).union(thin_rec_wall).buffer(0)
            wl_plumb = wl_sim.difference(thin_over).union(thin_rec_wall).buffer(0)

            FOOT[i] = FOOT[i].difference(rg_u).union(fo_plumb).buffer(0)
            WALL[i] = WALL[i].difference(rg_u).union(wl_plumb).buffer(0)

    return XFORMS


def transform_ops_and_rooms(ops, rooms, xform):
    s, R, t = xform
    if s == 1.0 and np.allclose(R, np.eye(2)) and np.allclose(t, 0.0):
        return ops, rooms
    return [_apply_op(o, s, R, t) for o in ops], [_apply_room(r, s, R, t) for r in rooms]


def _snap_outer_face(c_xy, outv, fo_boundary, max_shift=0.45):
    """Find the outermost intersection of ray (c_xy +/- max_shift * outv) with fo_boundary."""
    if fo_boundary is None or fo_boundary.is_empty:
        return c_xy
    ray = LineString([c_xy - outv * max_shift, c_xy + outv * max_shift])
    inter = ray.intersection(fo_boundary)
    if inter is None or inter.is_empty:
        return c_xy
    pts = []
    if inter.geom_type == 'Point':
        pts.append(np.array(inter.coords[0], float))
    elif inter.geom_type == 'MultiPoint':
        pts.extend(np.array(p.coords[0], float) for p in inter.geoms)
    elif inter.geom_type in ('LineString', 'MultiLineString', 'GeometryCollection'):
        for g in (inter.geoms if hasattr(inter, 'geoms') else [inter]):
            if g.geom_type == 'Point':
                pts.append(np.array(g.coords[0], float))
            elif g.geom_type == 'LineString':
                pts.extend(np.array(p, float) for p in g.coords)
    if not pts:
        return c_xy
    return max(pts, key=lambda p: float((p - c_xy) @ outv))


def snap_exterior_openings(w, i, ops, ref_ops, fo_u, ends_fn, tol_along=0.60, tol_across=0.65):
    """Snap exterior openings on (w, i) onto the vertical axes of stacked openings in ref_ops,
    match widths where they are the same window type, and plumb outer jambs to fo_u.boundary."""
    fo_b = fo_u.boundary if fo_u is not None else None
    out_ops = []

    for o in ops:
        k = o['kind']
        if k not in ('window', 'extdoor'):
            out_ops.append(o)
            continue
        # Skip MainHouse L1 south-steps buried openings or EastWing L1 huge north doorway
        e = ends_fn(o)
        A0, B0, A1, B1, outv = e['A0'], e['B0'], e['A1'], e['B1'], e['outv']
        v = B0 - A0
        w_uo = float(np.hypot(*v))
        if w_uo < 0.1:
            out_ops.append(o)
            continue
        u_uo = v / w_uo
        c_uo = (A0 + B0) / 2.0
        dep_uo = max(0.35, float(np.hypot(*((A0 + B0) / 2.0 - (A1 + B1) / 2.0))))

        # Find best matching reference opening
        best = None
        for ridx, lo in enumerate(ref_ops):
            if float(outv @ lo['out']) < 0.90:
                continue
            dv = c_uo - lo['c']
            dn = abs(float(dv @ lo['out']))
            dt = abs(float(dv @ lo['u']))
            if dn <= tol_across and dt <= tol_along:
                if best is None or dt < best[0]:
                    best = (dt, ridx, lo)

        if best is not None:
            _, ridx, lo = best
            u_new = lo['u']
            out_new = lo['out']
            # Decide target width
            arch = (w == 'EastWing' and i == 2 and
                    ((o['c'][0] < 13.2 and o['c'][1] > 27) or (o['c'][1] > 39 and o['c'][0] < 16.6)))
            w_new = w_uo
            if w == 'MainHouse' and i == 3:
                w_new = w_uo  # keep surveyed L3 sash width (1.38 m)
            elif arch:
                w_new = w_uo  # keep arched stair-hall window width
            elif k == 'window' and lo['kind'] == 'window' and abs(w_uo - lo['w']) <= 0.35:
                w_new = lo['w']
            elif k == 'window' and lo['kind'] == 'extdoor' and w == 'EastWing' and i == 2 and np.hypot(lo['c'][0] - 25.91, lo['c'][1] - 28.591) < .3:
                # East Wing octagonal bay centre window: normal sash width, averaged from the sash windows beside the door
                bay = [r['w'] for r in ref_ops if r['kind'] == 'window' and 0 < np.hypot(*(np.asarray(r['c']) - lo['c'])) < 4
                       and np.asarray(r['c'])[0] > 24.5]
                if bay:
                    w_new = float(np.mean(bay))

            # Snap outer face centre to plumbed fo_u boundary along out_new from lo['c']
            p_out = _snap_outer_face(lo['c'], out_new, fo_b, max_shift=0.45)
            # Keep exact along-wall axis of lo['c']!
            p_out = lo['c'] + out_new * float((p_out - lo['c']) @ out_new)
            A0n = p_out - u_new * (w_new / 2.0)
            B0n = p_out + u_new * (w_new / 2.0)
            A1n = A0n - out_new * dep_uo
            B1n = B0n - out_new * dep_uo
            cn = (A0n + B0n + A1n + B1n) / 4.0
            out_ops.append(dict(o, quad=[A0n.tolist(), B0n.tolist(), B1n.tolist(), A1n.tolist()],
                                c=cn.tolist(), u=u_new.tolist(), out=out_new.tolist(), w=w_new, dep=dep_uo))
        else:
            # Unmatched exterior opening: still plumb its outer face to fo_u.boundary if wall moved
            p_out = _snap_outer_face(c_uo, outv, fo_b, max_shift=0.35)
            shift = outv * float((p_out - c_uo) @ outv)
            if float(np.hypot(*shift)) > 0.005:
                A0n, B0n = A0 + shift, B0 + shift
                A1n, B1n = A0n - outv * dep_uo, B0n - outv * dep_uo
                cn = (A0n + B0n + A1n + B1n) / 4.0
                out_ops.append(dict(o, quad=[A0n.tolist(), B0n.tolist(), B1n.tolist(), A1n.tolist()],
                                    c=cn.tolist()))
            else:
                out_ops.append(o)
    return out_ops


def cut_quad(o, ends_fn, pad_out=0.40, pad_in=0.15, rooms=None, wl=None):
    """Extended opening quad for clean boolean wall subtraction (cuts completely through thick exterior walls)."""
    if o['kind'] not in ('window', 'extdoor'):
        return Polygon(o['quad']).buffer(0)
    e = ends_fn(o)
    outv = e['outv']
    A0_0, B0_0, A1_0, B1_0 = e['A0'], e['B0'], e['A1'], e['B1']
    c = (A0_0 + B0_0) / 2.0
    dep = float(np.hypot(*(c - (A1_0 + B1_0) / 2.0)))
    cut_dep = dep + pad_in
    # Measure actual wall thickness inward from the outer face until reaching the room behind the wall
    t_room = None
    if rooms:
        ray = LineString([c - outv * 0.02, c - outv * 1.45])
        for rp in rooms:
            if not ray.intersects(rp):
                continue
            inter = ray.intersection(rp)
            if inter.is_empty:
                continue
            pts = []
            for g in (inter.geoms if hasattr(inter, 'geoms') else [inter]):
                if hasattr(g, 'coords'):
                    pts.extend(g.coords)
            if pts:
                t_min = min(float((c - np.array(p[:2])) @ outv) for p in pts)
                if 0.15 < t_min < (t_room if t_room is not None else 1.45):
                    t_room = t_min
    if t_room is not None:
        cut_dep = max(cut_dep, t_room + 0.06)
    elif wl is not None and not wl.is_empty:
        # No room polygon (e.g. stairwell/landing/unlabelled space): cut through the first wall span up to 1.35 m
        ray = LineString([c - outv * 0.02, c - outv * 1.35])
        inter = ray.intersection(wl)
        if not inter.is_empty:
            segs = [g for g in (inter.geoms if hasattr(inter, 'geoms') else [inter]) if g.geom_type == 'LineString' and g.length > 1e-4]
            if segs:
                # Find the outermost wall segment(s) within the exterior wall thickness (gap < 0.25 m)
                spans = sorted((min(float((c - np.array(p[:2])) @ outv) for p in s.coords),
                                max(float((c - np.array(p[:2])) @ outv) for p in s.coords)) for s in segs)
                t_end = spans[0][1]
                for s0, s1 in spans[1:]:
                    if s0 - t_end < 0.25 and s1 <= 1.30:
                        t_end = max(t_end, s1)
                    else:
                        break
                cut_dep = max(cut_dep, min(1.30, t_end + 0.06))
    A0 = A0_0 + outv * pad_out
    B0 = B0_0 + outv * pad_out
    B1 = B0_0 - outv * cut_dep
    A1 = A0_0 - outv * cut_dep
    return Polygon([A0, B0, B1, A1]).buffer(0)


def dedupe_refs(refs):
    """Collapse nested frame+splay outlines on the reference floor, keeping the outermost face."""
    keep = []
    for d in refs:
        hit = None
        for idx, k in enumerate(keep):
            if float(d['out'] @ k['out']) > 0.90:
                dv = d['c'] - k['c']
                if abs(float(dv @ k['u'])) < 0.55 and float(np.hypot(*dv)) < 1.05:
                    hit = idx
                    break
        if hit is None:
            keep.append(d)
        elif float((d['c'] - keep[hit]['c']) @ d['out']) > 0.02:
            keep[hit] = d
    return keep
