# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy"]
# ///
"""Tag the turning parts of a two-wheeler prop, in place: adds part:'<base64 uint8 per vertex>'
(0 frame, 1 rear wheel, 2 front wheel, 3 cranks) and hubs:[[y,z,r] rear, front, crank].
  uv run tools/props/tag_wheels.py src/props/roadbike.js --crank .27,-.095,.24"""
import argparse, base64, re
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
ap = argparse.ArgumentParser(); ap.add_argument('file'); ap.add_argument('--crank', default=''); ap.add_argument('--wheels', default='', help='y,z,r rear / y,z,r front')
a = ap.parse_args(); s = open(a.file).read()
g = lambda k: base64.b64decode(re.search(k + r":'([^']+)'", s).group(1))
P = np.frombuffer(g('pos'), '<i2').reshape(-1, 3) / 1000; F = np.frombuffer(g('idx'), '<u2').reshape(-1, 3).astype(int)
_, w = np.unique(np.round(P, 3), axis=0, return_inverse=True); w = w.ravel(); W = w[F]
e = np.r_[W[:, :2], W[:, 1:]]
n, l = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(w.max() + 1,) * 2), directed=False)
L = l[w]; part = np.zeros(len(P), 'u1')
hubs = []
if a.wheels: hubs = [[float(x) for x in h.split(',')] for h in a.wheels.split('/')]
for end in () if a.wheels else (-1, 1):   # tyres: the lowest ground contact at each end
    q = P[(P[:, 2] * end > 0) & (abs(P[:, 0]) < .03)]
    z = q[q[:, 1] < .012][:, 2]; z = (z.min() + z.max()) / 2
    rim = abs(P[(P[:, 2] * end > 0)][:, 2]).max(); r = rim - abs(z); hubs.append([r, z, r])
if a.crank: hubs.append([float(x) for x in a.crank.split(',')])
for c in range(n):
    m = L == c; q = P[m]
    if not len(q): continue
    for k, (y, z, r) in enumerate(hubs[:2]):
        d = np.hypot(q[:, 1] - y, q[:, 2] - z)
        mid = np.hypot((q[:, 1].min() + q[:, 1].max()) / 2 - y, (q[:, 2].min() + q[:, 2].max()) / 2 - z)
        if d.max() < r * 1.03 and (mid < .035 or a.crank and abs(q[:, 0]).max() < .036): part[m] = k + 1
    if a.crank:
        y, z, r = hubs[2]
        if np.hypot(q[:, 1] - y, q[:, 2] - z).max() < r and abs(q[:, 0]).max() > .035: part[m] = 3
print(a.file, 'hubs', np.round(hubs, 3).tolist(), 'verts by part', np.bincount(part, minlength=4))
s = re.sub(r",part:'[^']*',hubs:\[\[.*?\]\]", '', s)
s = s.rstrip()[:-1] + f",part:'{base64.b64encode(part.tobytes()).decode()}',hubs:{[[round(float(x), 3) for x in h] for h in hubs]}".replace(' ', '') + '}\n'
open(a.file, 'w').write(s)
