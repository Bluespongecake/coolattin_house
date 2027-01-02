"""Solve the cameras of build/viewer/photos/cams.json again from the marked corners in that file, and print the miss of each corner.
  cd build; venv/bin/python ../survey/photo_solve.py [--write]
A corner is [u, v, x, y, z]: its place in the picture (0..1, from the top left) and on the model (plan metres). Correct x, y, z when the model moves.
The lens f stays as it is (it came out within 2% of the iPhone's own, EXIF 35 mm equivalent / 34.6); position and direction are solved. Over 9 px median: leave the picture out."""
import json, math, sys, numpy as np
from scipy.optimize import least_squares
F = 'viewer/photos/cams.json'; C = json.load(open(F)); bad = 0
def proj(x, X, W, H, f):  # yaw, pitch, roll as three.js YXZ; plan (x, y, z) -> three (x, z, -y)
    a, b, c = x[3:6]; ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    M = np.array([[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]) @ np.array([[1, 0, 0], [0, cb, -sb], [0, sb, cb]]) @ np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
    d = X - x[:3]; q = np.column_stack([d[:, 0], d[:, 2], -d[:, 1]]) @ M; z = np.maximum(-q[:, 2], .05); f = f * W
    return np.column_stack([W / 2 + f * q[:, 0] / z, H / 2 - f * q[:, 1] / z])
for c in C:
    k = 1280 / max(1, c['aspect']); W, H = k, k * c['aspect']; P = np.array(c['pts']); uv = P[:, :2] * [W, H]; X = P[:, 2:]; f = c['f']
    def res(x):
        e = proj(x, X, W, H, f) - uv; n = np.hypot(*e.T) + 1e-9; return (e * np.sqrt(4 * np.log1p(n / 4) / n)[:, None]).ravel()
    x = least_squares(res, [*c['pos'], c['yaw'], c['pitch'], c['roll']], x_scale=[.1, .1, .1, .02, .02, .02], max_nfev=500).x; e = np.hypot(*(proj(x, X, W, H, f) - uv).T); m = float(np.median(e)); bad += m > 9
    print(f"{c['title']:34s} median {m:4.1f} px  worst {e.max():3.0f}  of {len(e)} corners  moved {np.linalg.norm(x[:3] - c['pos']):.2f} m{'  LEAVE OUT' if m > 9 else ''}")
    c.update(pos=[round(v, 3) for v in x[:3]], yaw=round(x[3], 5), pitch=round(x[4], 5), roll=round(x[5], 5), err=round(m, 1))
if '--write' in sys.argv: open(F, 'w').write('[\n' + ',\n'.join(json.dumps(c, separators=(',', ':')) for c in C) + '\n]\n')
sys.exit(bad > 0)
