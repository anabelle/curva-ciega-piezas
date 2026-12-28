"""Cloth: extended position-based dynamics with many small steps (after Macklin et al., "Small Steps in Physics Simulation").
Own code. Threads keep their length, cross threads and bends give way by stiffness; it lies on a body given as points with normals."""
import numpy as np
from numba import njit
from scipy.spatial import cKDTree

def links(faces, n):
    """Edges, diagonals of quads, and pairs two threads apart (for bending)."""
    edge, diag = {}, set()
    nb, same = [[] for _ in range(n)], [set() for _ in range(n)]
    for f in faces:
        k = len(f)
        if k == 4: diag.add((min(f[0], f[2]), max(f[0], f[2]))); diag.add((min(f[1], f[3]), max(f[1], f[3])))
        for i in range(k):
            a, b = int(f[i]), int(f[(i + 1) % k])
            if (min(a, b), max(a, b)) not in edge: edge[(min(a, b), max(a, b))] = 0; nb[a].append(b); nb[b].append(a)
        for a in f: same[a].update(f)
    bend = {(min(a, b), max(a, b)) for q in nb for i, a in enumerate(q) for b in q[:i] if b not in same[a]}
    pairs = lambda s: np.array(sorted(s), np.int64).reshape(-1, 2)
    return pairs(edge), pairs(diag), pairs(bend)

@njit(cache=True, fastmath=True)
def step(p, v, w, E, L, C, cp, cn, thick, fric, n_sub, dt, g, damp, air, wind, cell, sr, order, start, H, target, tk, rest):
    n = len(p); h = dt / n_sub; q = np.empty_like(p)
    for s in range(n_sub):
        for i in range(n):
            for k in range(3): q[i, k] = p[i, k]
            if w[i] == 0:
                for k in range(3): p[i, k] = target[i, k]
                continue
            v[i, 1] -= g * h
            for k in range(3):
                v[i, k] += (wind[k] - v[i, k]) * air * h; p[i, k] += v[i, k] * h
        for e in range(len(E)):
            a, b = E[e]; wa, wb = w[a], w[b]
            if wa + wb == 0: continue
            dx, dy, dz = p[b, 0] - p[a, 0], p[b, 1] - p[a, 1], p[b, 2] - p[a, 2]
            l = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
            k = (l - L[e]) / (wa + wb + C[e] / (h * h)) / l
            p[a, 0] += wa * k * dx; p[a, 1] += wa * k * dy; p[a, 2] += wa * k * dz
            p[b, 0] -= wb * k * dx; p[b, 1] -= wb * k * dy; p[b, 2] -= wb * k * dz
        for i in range(n):
            if w[i] == 0: continue
            d = (p[i, 0] - cp[i, 0]) * cn[i, 0] + (p[i, 1] - cp[i, 1]) * cn[i, 1] + (p[i, 2] - cp[i, 2]) * cn[i, 2] - thick
            if d < 0 and d > -.09:
                for k in range(3): p[i, k] -= d * cn[i, k]
                mx, my, mz = p[i, 0] - q[i, 0], p[i, 1] - q[i, 1], p[i, 2] - q[i, 2]
                mn = mx * cn[i, 0] + my * cn[i, 1] + mz * cn[i, 2]; mx -= mn * cn[i, 0]; my -= mn * cn[i, 1]; mz -= mn * cn[i, 2]
                m = np.sqrt(mx * mx + my * my + mz * mz) + 1e-12; f = min(1., fric * -d / m)
                p[i, 0] -= mx * f; p[i, 1] -= my * f; p[i, 2] -= mz * f
            if tk[i] > 0:
                for k in range(3): p[i, k] += (target[i, k] - p[i, k]) * tk[i]
            if p[i, 1] < .004: p[i, 1] = .004
        if sr > 0 and s % 4 == 0:
            for i in range(n):
                cx, cy, cz = int(np.floor(p[i, 0] / cell)), int(np.floor(p[i, 1] / cell)), int(np.floor(p[i, 2] / cell))
                for ax in (-1, 0, 1):
                    for ay in (-1, 0, 1):
                        for az in (-1, 0, 1):
                            key = ((cx + ax) * 73856093 ^ (cy + ay) * 19349663 ^ (cz + az) * 83492791) % H
                            for u in range(start[key], start[key + 1]):
                                j = order[u]
                                if j <= i: continue
                                dx, dy, dz = p[j, 0] - p[i, 0], p[j, 1] - p[i, 1], p[j, 2] - p[i, 2]
                                l2 = dx * dx + dy * dy + dz * dz
                                if l2 >= sr * sr or l2 < 1e-12: continue
                                if (rest[i, 0] - rest[j, 0]) ** 2 + (rest[i, 1] - rest[j, 1]) ** 2 + (rest[i, 2] - rest[j, 2]) ** 2 < 2.3 * sr * sr: continue
                                l = np.sqrt(l2); k = .5 * (sr - l) / l
                                if w[i] > 0: p[i, 0] -= k * dx; p[i, 1] -= k * dy; p[i, 2] -= k * dz
                                if w[j] > 0: p[j, 0] += k * dx; p[j, 1] += k * dy; p[j, 2] += k * dz
        for i in range(n):
            for k in range(3): v[i, k] = 0 if w[i] == 0 else (p[i, k] - q[i, k]) / h * (1 - damp * h)

@njit(cache=True)
def grid(p, cell, H):
    n = len(p); key = np.empty(n, np.int64); start = np.zeros(H + 1, np.int64)
    for i in range(n):
        key[i] = (int(np.floor(p[i, 0] / cell)) * 73856093 ^ int(np.floor(p[i, 1] / cell)) * 19349663 ^ int(np.floor(p[i, 2] / cell)) * 83492791) % H
        start[key[i] + 1] += 1
    for i in range(H): start[i + 1] += start[i]
    at = start[:-1].copy(); order = np.empty(n, np.int64)
    for i in range(n): order[at[key[i]]] = i; at[key[i]] += 1
    return order, start

def seams(rest, faces, reach=.013):
    """Edges of the cloth that lie close together without being joined: buttoned fronts, pockets, cuffs. Pairs to keep together."""
    e, d, b = links(faces, len(rest)); count = {}
    for f in faces:
        for i in range(len(f)): k = (min(f[i], f[(i + 1) % len(f)]), max(f[i], f[(i + 1) % len(f)])); count[k] = count.get(k, 0) + 1
    rim = np.array(sorted({a for k, c in count.items() if c == 1 for a in k}), int)
    if not len(rim): return np.zeros((0, 2), int)
    near = [set() for _ in range(len(rest))]
    for a, c in np.concatenate([e, d, b]): near[a].add(c); near[c].add(a)
    two = lambda a: near[a] | {x for y in near[a] for x in near[y]}
    out = []; tree = cKDTree(rest)
    for a in rim:
        own = two(a); q = [c for c in tree.query_ball_point(rest[a], reach) if c != a and c not in own]
        if q: q.sort(key=lambda c: np.sum((rest[c] - rest[a]) ** 2)); out += [(a, c) for c in q[:2]]
    return np.array(out, int).reshape(-1, 2)

def drape(p, faces, body, normals, rest=None, seconds=3., fps=60, sub=20, bend=1e-4, shear=2e-6, stretch=1e-8, grow=1., thick=.004, friction=.5, damp=2., air=.6,
          wind=(0, 0, 0), pin=None, target=None, hold=None, self_dist=0., gravity=9.81, moving=None, log=None, stitch=None):
    """p: vertices at the start; rest: vertices that give the lengths (metres of cloth). pin: 1 does not move (stays on `target`).
    target/hold: pull each point softly to a place. moving(t): (body, normals, target) as time goes by. Compliances per unit mass."""
    p = np.array(p, float); n = len(p); rest = p.copy() if rest is None else np.asarray(rest, float)
    if rest.shape[1] == 2: rest = np.c_[rest, np.zeros(len(rest))]
    e, d, b = links(faces, n)
    E = np.concatenate([e, d, b]); C = np.concatenate([np.full(len(e), stretch), np.full(len(d), shear), np.full(len(b), bend)])
    if stitch is not None and len(stitch): E = np.concatenate([E, stitch]); C = np.concatenate([C, np.full(len(stitch), 1e-8)])
    L = np.linalg.norm(rest[E[:, 0]] - rest[E[:, 1]], axis=1) * grow
    # Not in the order they were made: otherwise the cloth pulls to one side.
    o = np.random.default_rng(1).permutation(len(E)); E, C, L = E[o], C[o], L[o]
    w = np.ones(n) if pin is None else 1. - (np.asarray(pin) >= 1); v = np.zeros_like(p)
    tk = np.zeros(n) if hold is None else np.asarray(hold, float).copy(); tg = p.copy() if target is None else np.asarray(target, float).copy()
    tree = cKDTree(body); H = 20011
    for f in range(int(seconds * fps)):
        if moving: body, normals, tg = moving(f / fps); tree = cKDTree(body)
        _, i = tree.query(p)
        cell = max(self_dist, 1e-3); order, start = grid(p, cell, H)
        step(p, v, w, E, L, C, body[i], normals[i], thick, friction, sub, 1 / fps, gravity, damp, air, np.asarray(wind, float), cell, self_dist, order, start, H, tg, tk, rest)
        if log and f % 60 == 59: log(f'  cloth {f + 1}: speed {np.linalg.norm(v, axis=1).mean():.3f}', flush=True)
    return p
