#!/usr/bin/env python3
"""Check outside windows whose glass has wall solid behind or within the opening before reaching the room.
Uses exact LineString ray intersection so even 1 mm wall slivers are caught.
Usage: check_windows_wall_behind.py model.json [-v]
"""
import json, sys, numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.strtree import STRtree

def check(M, verbose=False):
    EL = [(e, Polygon(e['ext'], e['holes']).buffer(0)) for e in M['elements'] if e['kind'] == 'Walls']
    TR = STRtree([p for _, p in EL])
    RM = [(r, Polygon(r['poly'], r['holes']).buffer(0)) for r in M['rooms']]
    RTR = STRtree([p for _, p in RM])
    hits = []
    ext_wins = [w for w in M['windows'] if w.get('ext') and not w.get('dummy')]
    for w in ext_wins:
        a=np.array(w['a'],float); b=np.array(w['b'],float); ai=np.array(w['ai'],float); bi=np.array(w['bi'],float)
        c=(a+b)/2; u=b-a; wd=float(np.hypot(*u))
        if wd < 1e-6: continue
        u/=wd; o=np.array(w['out'],float); o/=np.hypot(*o); o=o-u*(o@u); o/=np.hypot(*o)
        zm=(w['z0']+w['z1'])/2
        # Find distance where inward ray enters a room on this floor (up to 1.3m)
        full_ray = LineString([c - o * 0.02, c - o * 1.30])
        t_stop = 1.15
        for idx in RTR.query(full_ray):
            r, rp = RM[idx]
            if r['floor'] != w['floor']: continue
            inter = full_ray.intersection(rp)
            if not inter.is_empty:
                # Project closest point of intersection along -o from c
                coords = []
                for g in (inter.geoms if hasattr(inter, 'geoms') else [inter]):
                    if hasattr(g, 'coords'):
                        coords.extend(g.coords)
                if coords:
                    ts = [float((c - np.array(p[:2])) @ o) for p in coords]
                    t_min = min(ts)
                    if 0.05 < t_min < t_stop:
                        t_stop = t_min
        if t_stop == 1.15:      # no room straight behind: a partition meets the wall at the middle of the window (as drawn at MiddleYard-L2-window-57), so look only as deep as the recess
            t_stop = max(0.2, float((c - (ai + bi) / 2) @ o) + 0.05)
        # Ray from just inside outer face to room entry (minus 1cm margin)
        test_ray = LineString([c - o * 0.02, c - o * max(0.20, t_stop - 0.01)])
        wall_len = 0.0
        for idx in TR.query(test_ray):
            e, ep = EL[idx]
            if not (e['z0'] < zm < e['z1']): continue
            inter = test_ray.intersection(ep)
            if not inter.is_empty and inter.length > 1e-4:
                wall_len += inter.length
        if wall_len > 1e-4:
            hits.append((w['name'], [round(float(c[0]), 2), round(float(c[1]), 2), round(float(zm), 2)], round(t_stop, 2), round(wall_len, 3)))
    print(f"Outside windows with wall behind/in glass: {len(hits)} / {len(ext_wins)}")
    if verbose:
        for name, pos, ts, wl in hits:
            print(f"  {name:32s} at ({pos[0]:6.2f}, {pos[1]:6.2f}, z={pos[2]:5.2f}) room_at={ts:.2f}m wall_thick={wl:.3f}m")
    return hits

if __name__ == '__main__':
    M = json.load(open(sys.argv[1]))
    sys.exit(bool(check(M, '-v' in sys.argv)))
