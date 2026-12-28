# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Buildings beside the road: data-cache/overture-buildings.json → data-cache/buildings.json.

Each kept footprint (centroid within 120 m of the centreline) becomes an oriented
box: road station d, signed offset l (+ right of travel), long side `len`, `wid`,
`yaw` of the long side relative to the road heading, area, height/levels when
known, and a class guess: 'galpon' (long narrow farm/poultry shed), 'large', 'house'.
Run after tools/route/overture_buildings.py:  uv run tools/route/buildings.py
"""
import collections, json, math, os, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree, ConvexHull
sys.path.insert(0, os.path.dirname(__file__))
from build_choachi import road_line, to_local, CACHE

REACH = 120.0
_, line = road_line()
tree = cKDTree(line)
tan = np.gradient(line, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
right = np.stack([tan[:, 1], -tan[:, 0]], 1)


def min_rect(p):
    """Minimum-area oriented rectangle: (centre, long, short, angle of long side)."""
    try:
        h = p[ConvexHull(p).vertices]
    except Exception:
        h = p
    best = None
    for i in range(len(h)):
        e = h[(i + 1) % len(h)] - h[i]
        n = np.hypot(*e)
        if n < 1e-6:
            continue
        u = e / n; v = np.array([-u[1], u[0]])
        a, b = h @ u, h @ v
        area = (a.max() - a.min()) * (b.max() - b.min())
        if best is None or area < best[0]:
            c = u * (a.max() + a.min()) / 2 + v * (b.max() + b.min()) / 2
            la, lb = a.max() - a.min(), b.max() - b.min()
            ang = math.atan2(u[1], u[0]) if la >= lb else math.atan2(v[1], v[0])
            best = (area, c, max(la, lb), min(la, lb), ang)
    return best[1:]


src = json.loads((CACHE / 'overture-buildings.json').read_text())
out = []
for b in src:
    ring = np.array(b['ring'], float)
    e, n = to_local(ring[:, 1], ring[:, 0])
    p = np.stack([e, n], 1)
    c0 = p.mean(0)
    dist, i = tree.query(c0)
    if dist > REACH or len(p) < 4:
        continue
    c, L, Wd, ang = min_rect(p[:-1] if np.allclose(p[0], p[-1]) else p)
    dist, i = tree.query(c)
    if dist > REACH:
        continue
    road = math.atan2(tan[i, 1], tan[i, 0])
    yaw = (ang - road + math.pi / 2) % math.pi - math.pi / 2
    area = float(abs(np.dot(p[:-1, 0], p[1:, 1]) - np.dot(p[1:, 0], p[:-1, 1])) / 2)
    guess = 'galpon' if L >= 25 and L / max(Wd, .1) >= 2.8 else 'large' if area > 400 else 'house'
    out.append({'x': round(float(c[0] - line[0, 0]), 2), 'z': round(float(-(c[1] - line[0, 1])), 2), 'ang': round(ang, 4),
                'd': int(i), 'l': round(float((c - line[i]) @ right[i]), 1), 'len': round(float(L), 1),
                'wid': round(float(Wd), 1), 'yaw': round(yaw, 3), 'area': round(area), 'height': b.get('height'),
                'levels': b.get('levels'), 'class': b.get('class'), 'src': b['sources'][0] if b['sources'] else None,
                'guess': guess})
out.sort(key=lambda o: o['d'])
(CACHE / 'buildings.json').write_text(json.dumps(out))
print(len(out), 'buildings within', REACH, 'm;', collections.Counter(o['guess'] for o in out))
print('per 5 km:', sorted(collections.Counter(o['d'] // 5000 * 5 for o in out).items()))
print('galpones per 5 km:', sorted(collections.Counter(o['d'] // 5000 * 5 for o in out if o['guess'] == 'galpon').items()))
print('sources:', collections.Counter(o['src'] for o in out).most_common())
for o in sorted(out, key=lambda o: -o['area'])[:8]:
    print(o)
