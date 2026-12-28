"""Takes the makers' marks off the copies of the cars that go in the shared folder. The game's own files are only read.
  drop: the loose parts that lie whole inside a box, [least x, y, z], [most x, y, z].
  copy: a loose part put again somewhere else, to go on with a grille where the badge stood: box, shift, and how much more it leans (z for each y).
  cap: closes the seat of a badge with the paint round it: the right half of its rim (x, y), from the bottom up; the left is its mirror.
Metres, in the frame of the GLB: the front at +z, the left side at +x."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

BODY, WHEEL = 0, 1
def both(op, lo, hi, *more):
    """The same on the other side."""
    return [(op, BODY, lo, hi, *more), (op, BODY, [-hi[0], *lo[1:]], [-lo[0], *hi[1:]], *([[-more[0][0], *more[0][1:]], more[1]] if more else []))]

MARKS = {
    'renault-duster': [('drop', BODY, [-.09, .74, 2.04], [.09, .90, 2.12]), ('drop', BODY, [-.09, 1.04, -2.12], [.09, 1.16, -2.04]),
                       ('cap', BODY, [2.06, 2.10], [(0, .778), (.013, .778), (.030, .787), (.044, .810), (.051, .827), (.064, .874), (.032, .875), (0, .876)])],
    # In the front the rings go with the plate behind them, and the bars of the honeycomb go on over the gap.
    'audi-a3': [('drop', BODY, [-.14, .572, 2.1], [.14, .68, 2.26]), *both('drop', [.11, .595, 2.17], [.22, .625, 2.23]),
                ('copy', BODY, [-.06, .56, 2.19], [.06, .592, 2.24], [0, .034, -.009], -.12), ('copy', BODY, [-.06, .56, 2.19], [.06, .592, 2.24], [0, .069, -.0245], -.3),
                *both('copy', [.02, .544, 2.19], [.138, .571, 2.24], [.001, .034, -.0055], -.1), *both('copy', [.02, .544, 2.19], [.138, .571, 2.24], [.0005, .069, -.017], -.22),
                *both('copy', [.02, .544, 2.19], [.138, .571, 2.24], [-.001, .104, -.036], -.35), *both('copy', [.1, .561, 2.18], [.218, .589, 2.24], [-.001, .035, -.0095], -.1),
                ('drop', BODY, [-.12, .92, -2.2], [.12, 1., -2.1]), ('drop', BODY, [.36, .72, -2.15], [.49, .78, -2.09])],
    'hyundai-tucson': [('drop', BODY, [-.11, .73, 2.1], [.11, .86, 2.2]), ('drop', BODY, [-.11, 1.04, -2.24], [.11, 1.16, -2.19])],
    'renault-logan': [('drop', BODY, [-.05, .6, 2.], [.05, .73, 2.09]), ('drop', BODY, [-.06, .88, -2.1], [.06, 1.01, -2.03]),
                      ('cap', BODY, [2.02, 2.09], [(0, .598), (.015, .598), (.018, .601), (.023, .613), (.034, .640), (.044, .664), (.032, .691), (.018, .719), (.015, .721), (0, .721)])],
    'renault-9': [('drop', BODY, [-.04, .58, 1.92], [.04, .67, 1.97])],
    'renault-4': [('drop', BODY, [-.02, .58, 1.725], [.06, .67, 1.745])],
    'chevrolet-monza': [('drop', WHEEL, [-.11, -.03, -.06], [-.08, .03, .06])],
    'cadillac-62': [('drop', BODY, [-.25, .84, 2.67], [.25, .93, 2.78]), ('drop', BODY, [-.25, .76, -2.8], [.25, .84, -2.7])],
}
TURN = np.array([-1, 1, -1.])

def loose(v, tri):
    """Which loose part each triangle belongs to: corners closer than 1/6 mm are the same."""
    k = np.unique(np.round(v[:, :3] / 2).astype(int), axis=0, return_inverse=True)[1].ravel()[tri]; n = k.max() + 1
    return connected_components(coo_matrix((np.ones(2 * len(k)), (np.r_[k[:, 0], k[:, 1]], np.r_[k[:, 1], k[:, 2]])), shape=(n, n)), directed=False)[1][k[:, 0]]

def unbadge(car, per, groups):
    groups = list(groups)
    for op, g, a, b, *more in MARKS.get(car, []):
        v, tri = groups[g]; p = v[:, :3] / per * TURN
        if op == 'cap': tri = cap(v, tri, p, a, b)
        else:
            part = loose(v, tri); out = ((p < a) | (p > b)).any(1)[tri].any(1); mark = ~np.isin(part, np.unique(part[out]))
            if not mark.any(): raise SystemExit(f'{car}: nothing to {op} in {a} {b}')
            if op == 'drop': tri = tri[~mark]
            else:
                used, t = np.unique(tri[mark], return_inverse=True); q = p[used]; shift, lean = more; new = v[used].copy()
                q = q + shift + np.c_[np.zeros((len(q), 2)), lean * (q[:, 1] - (q[:, 1].min() + q[:, 1].max()) / 2)]
                new[:, :3] = np.rint(q * TURN * per); tri = np.r_[tri, (t.reshape(-1, 3) + len(v)).astype(tri.dtype)]; v = np.r_[v, new]
        groups[g] = v, tri
    return groups

def cap(v, tri, p, depth, rim):
    # The corners of the paint that look forward, one for each point of the rim: their normals make the lid go on with what is round it.
    n = v[:, 3:6] * TURN; n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); live = np.zeros(len(v), bool); live[tri] = True
    good = np.where(live & (v[:, 6] == 0) & (n[:, 2] > .7) & (p[:, 2] > depth[0]) & (p[:, 2] < depth[1]))[0]
    def at(x, y):
        d = np.hypot(*(p[good, :2] - (x, y)).T)
        if d.min() > .003: raise SystemExit(f'no corner of the rim at {x} {y}')
        near = good[d < .003]; near = near[p[near, 2] > p[near, 2].max() - 2e-4]; return near[n[near, 2].argmax()]      # the rim, not the floor behind it
    row = [(at(-x, y), at(x, y)) for x, y in rim]; loop = p[[r for _, r in row] + [l for l, _ in row[::-1]], :2]
    # What lies whole inside the rim goes: the seat, its walls, and its floor.
    c = p[:, None, :2]; e, f = loop[None], np.roll(loop, -1, 0)[None]; w = f - e; long = (w ** 2).sum(-1)
    with np.errstate(all='ignore'):
        cross = ((e[..., 1] > c[..., 1]) != (f[..., 1] > c[..., 1])) & (c[..., 0] < e[..., 0] + (c[..., 1] - e[..., 1]) / w[..., 1] * w[..., 0])
        u = np.clip(np.where(long > 0, ((c - e) * w).sum(-1) / np.where(long > 0, long, 1), 0), 0, 1); edge = np.linalg.norm(c - e - u[..., None] * w, axis=-1).min(1) < 8e-4
    seat = ((cross.sum(1) % 2 == 1) | edge) & (p[:, 2] > depth[0]) & (p[:, 2] < depth[1]); tri = tri[~seat[tri].all(1)]
    new = [t for (a, b), (c, d) in zip(row, row[1:]) for t in ((a, b, d), (a, d, c)) if len(set(t)) == 3]
    return np.r_[tri, np.array(new, tri.dtype)]
