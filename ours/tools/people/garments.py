"""Clothes: pieces of the CC0 suits re-cut and simulated on the posed body, and pieces of our own (ruana, boots, hats)."""
import bpy, bmesh  # noqa
import numpy as np
import human as H, blend as B
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter

def pieces(obj):
    """Connected parts of a mesh: list of face indices, biggest first."""
    p = list(range(len(obj.v)))
    def root(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for f in obj.faces:
        for a in f[1:]: p[root(a)] = root(f[0])
    out = {}
    for i, f in enumerate(obj.faces): out.setdefault(root(f[0]), []).append(i)
    return sorted(out.values(), key=len, reverse=True)

def cut(obj, faces):
    """Only some faces, with vertices renumbered. Returns verts index, faces, uv per corner."""
    used = np.array(sorted({a for i in faces for a in obj.faces[i]})); new = {a: k for k, a in enumerate(used)}
    return used, [[new[a] for a in obj.faces[i]] for i in faces], [obj.vt[obj.uvs[i]] for i in faces]

def weights_on(obj, W):
    return np.stack([(W[i] * w[:, None]).sum(0) for i, w in obj.on])

def nearest(points, v, W, k=4):
    d, i = cKDTree(v).query(points, k=k); w = 1 / np.maximum(d, 1e-4) ** 2; w /= w.sum(1, keepdims=True)
    return np.einsum('pk,pkb->pb', w, W[i])

def noise(p, scale, seed=0, octaves=3):
    """Smooth 3D noise at points, about -1..1."""
    rng = np.random.default_rng(seed); out = 0
    for o in range(octaves):
        g = gaussian_filter(rng.standard_normal((48, 48, 48)), 1.2, mode='wrap'); g /= g.std() * 2
        q = p * scale * 2 ** o + 7.3 * o; f = np.floor(q).astype(int); t = q - f; t = t * t * (3 - 2 * t); s = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1):
                    s = s + g[(f[:, 0] + a) % 48, (f[:, 1] + b) % 48, (f[:, 2] + c) % 48] * np.where(a, t[:, 0], 1 - t[:, 0]) * np.where(b, t[:, 1], 1 - t[:, 1]) * np.where(c, t[:, 2], 1 - t[:, 2])
        out = out + s / 2 ** o
    return out

def square(wide, long, step, slit, drop, centre, corner=.03):
    """A square of cloth lying flat at height `drop`, with an opening for the head. slit: (half width, back, front) in metres.
    Returns vertices, quads and (u,v) in metres of the cloth."""
    nx, nz = int(round(wide / step)), int(round(long / step))
    x = np.linspace(-wide / 2, wide / 2, nx + 1); z = np.linspace(-long / 2, long / 2, nz + 1)
    X, Z = np.meshgrid(x, z); P = np.stack([X.ravel(), Z.ravel()], 1)
    a, zb, zf = slit; c, h = (zf + zb) / 2, (zf - zb) / 2
    r = np.hypot(P[:, 0] / a, (P[:, 1] - c) / h)
    # The grid is drawn onto the edge of the opening, so that it is a clean curve.
    ring = max(step / a, step / h) * .9
    keep = r > 1 - ring * .55
    near = keep & (r < 1 + ring * .5)
    P[near, 0] /= r[near]; P[near, 1] = c + (P[near, 1] - c) / r[near]
    ids = -np.ones(len(P), int); ids[keep] = np.arange(keep.sum())
    q = []
    for j in range(nz):
        for i in range(nx):
            f = [j * (nx + 1) + i, (j + 1) * (nx + 1) + i, (j + 1) * (nx + 1) + i + 1, j * (nx + 1) + i + 1]
            f = [ids[k] for k in f if ids[k] >= 0]
            if len(f) >= 3: q.append(f)
    uv = P[keep]
    return np.stack([uv[:, 0] + centre[0], np.full(len(uv), drop), uv[:, 1] + centre[1]], 1), q, uv

def remesh(o, voxel, smooth=8):
    m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = voxel; m.use_smooth_shade = True; B.apply(o, m.name)
    if smooth:
        m = o.modifiers.new('s', 'CORRECTIVE_SMOOTH' if 0 else 'SMOOTH'); m.iterations = smooth; m.factor = .5; B.apply(o, m.name)
    return o

def join(objs, name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = name; return objs[0]

def loft(name, rings, cap=True):
    """rings: (n, k, 3) closed rings."""
    n, k = rings.shape[:2]; v = rings.reshape(-1, 3); f = []
    for i in range(n - 1):
        for j in range(k): f.append([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j])
    if cap: f += [list(range(k))[::-1], [(n - 1) * k + j for j in range(k)]]
    return B.mesh(name, v, f)

def boot(side, ankle, knee, toe, high=.30, size=1.):
    """A rubber boot as worn on farms: round toe, loose shaft, thick ribbed sole with a heel. In the world, on the ground."""
    s = 1 if side == 'L' else -1
    fwd = np.array([toe[0] - ankle[0], 0, toe[2] - ankle[2]]); fwd /= np.linalg.norm(fwd); lat = np.array([fwd[2], 0, -fwd[0]])
    o = np.array([ankle[0], 0, ankle[2]])
    k = 48; t = np.linspace(0, 2 * np.pi, k, endpoint=False)
    # Foot: sections across, from heel (z=-.085) to toe (.205).
    zs = np.array([-.088, -.082, -.066, -.04, -.01, .03, .07, .11, .145, .172, .19, .2, .204]) * size
    w = np.array([.012, .026, .036, .04, .0405, .0425, .0475, .0515, .05, .043, .032, .02, .006]) * size
    top = np.array([.045, .08, .105, .12, .125, .115, .098, .082, .071, .063, .054, .045, .034]) * size
    shift = s * np.array([0, 0, 0, 0, -.001, -.002, -.003, -.004, -.006, -.008, -.01, -.011, -.012])
    rings = []
    for z, a, h, dx in zip(zs, w, top, shift):
        c, q = np.cos(t), np.sin(t); y = np.where(q > 0, .03 + (h - .03) * np.abs(q) ** .8, .03 - .02 * np.abs(q) ** .5); x = np.sign(c) * np.abs(c) ** .82 * a
        rings.append(o + np.outer(x + dx, lat) + np.outer(np.full(k, z), fwd) + np.outer(y, [0, 1, 0]))
    foot = loft('foot', np.array(rings))
    # Shaft along the leg.
    leg = (knee - ankle) / np.linalg.norm(knee - ankle); rings = []
    for h, a, b, back in ((.055, .038, .05, -.018), (.085, .0405, .052, -.012), (.12, .0425, .05, -.006), (.17, .0475, .052, -.004), (.22, .0535, .0585, -.006), (.27, .0575, .062, -.008), (high, .0585, .063, -.008)):
        c0 = ankle + leg * ((h - ankle[1]) / leg[1]) if h > ankle[1] else np.array([ankle[0], h, ankle[2]])
        rings.append(c0 + np.outer(np.cos(t) * a * size, lat) + np.outer(np.sin(t) * b * size + back, fwd))
    shaft = loft('shaft', np.array(rings))
    up = remesh(join([foot, shaft], 'boot' + side), .0045, 10)
    # Bends at the ankle, and a little unevenness: rubber that has been worn for years.
    v = B.coords(up); d = v - ankle; h = v[:, 1]; front = (d @ fwd)
    ridge = np.exp(-((h - .115 + front * .35) / .012) ** 2) + .8 * np.exp(-((h - .145 + front * .3) / .012) ** 2) - 1.1 * np.exp(-((h - .13 + front * .32) / .009) ** 2)
    n = np.array([p.normal for p in up.data.vertices]); n = B.to_o(n)
    B.set_coords(up, v + n * (.0032 * ridge * np.clip(.6 + front * 9, 0, 1) + .0022 * noise(v, 14, 3 if s > 0 else 4))[:, None])
    # Sole: its own outline, with a heel.
    def outline(grow, y0, y1, zmin=-.2, zmax=.3):
        zz = np.linspace(-.09 * size, .206 * size, 60); ww = np.interp(zz, zs, w) + grow; ww[[0, -1]] = .004; dx = np.interp(zz, zs, shift)
        m = (zz >= zmin) & (zz <= zmax); zz, ww, dx = zz[m], ww[m], dx[m]
        P = np.concatenate([np.stack([dx + ww, zz], 1), np.stack([dx - ww, zz], 1)[::-1]])
        return np.array([o + np.outer(P[:, 0], lat) + np.outer(P[:, 1], fwd) + np.array([0, y, 0]) for y in (y0, y1)])
    sole = loft('sole', outline(.0045 * size, .012, .032)); heel = loft('heel', outline(.004 * size, 0, .014, zmax=-.012 * size)); front_ = loft('front', outline(.004 * size, 0, .014, zmin=.045 * size))
    base = remesh(join([sole, heel, front_], 'sole' + side), .003, 3)
    # The rim, and the dark inside of the shaft.
    c0 = ankle + leg * ((high - ankle[1]) / leg[1]); rim = []
    for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
        g = .0035; rr = .0585 * size + g * np.cos(a); rb = .063 * size + g * np.cos(a)
        rim.append(c0 + leg * g * 1.6 * np.sin(a) + np.outer(np.cos(t) * rr, lat) + np.outer(np.sin(t) * rb - .008, fwd))
    rim = np.array(rim + [rim[0]]); rim = loft('rim', rim, cap=False)
    return up, base, rim

def hat(kind='felt', head=(.0775, .1), tall=.1, brim=.062, seed=1):
    """A felt hat around the origin (the line of the band at y=0), front at +z. Crown pinched in front, brim bent by use."""
    k, rows = 96, []
    t = np.linspace(0, 2 * np.pi, k, endpoint=False); a, b = head
    # Profile: from the edge of the brim inwards, up the crown, to the middle of the top. (r factor outward in m, height)
    for u in np.linspace(1, 0, 12): rows.append(('brim', u))
    for u in np.linspace(.04, 1, 16): rows.append(('side', u))
    for u in np.linspace(.94, 0, 14): rows.append(('top', u))
    out = []
    c, s = np.cos(t), np.sin(t)              # s=1: front
    for part, u in rows:
        if part == 'brim':
            r = u * brim * (1 + .06 * s); x, z = c * (a + r), s * (b + r)
            y = -.004 + .02 * u * u * np.abs(c) ** 1.5 - .013 * u * u * np.maximum(0, s) - .003 * u * u * np.maximum(0, -s)
        elif part == 'side':
            q = 1 - .13 * u ** 1.5 - .05 * u ** 7; x, z = c * a * q, s * b * q; y = tall * (u - .06 * u ** 6) * np.ones(k)
        else:
            q = .82 * np.sin(u * np.pi / 2) ** .8; x, z = c * a * q, s * b * q; y = tall * (.94 + .07 * (1 - u * u)) * np.ones(k)
        if part != 'brim':
            h = u if part == 'side' else 1.
            pinch = np.exp(-((np.abs(c) - .62) / .26) ** 2) * np.maximum(0, s) ** 1.0 * h ** 2     # two thumbs in front
            x = x * (1 - .2 * pinch); z = z * (1 - .1 * pinch)
            if part == 'top': y = y - tall * .24 * np.exp(-(x / .026) ** 2) * np.clip((z + .1) / .12, 0, 1)  # the crease along the top
            y = y + tall * .05 * h * s
        out.append(np.stack([x, y, z], 1))
    o = loft('hat', np.array(out), cap=False); v = B.coords(o)
    v += np.array([0, 1, 0]) * (.0035 * noise(v, 9, seed))[:, None] + .0018 * np.stack([noise(v, 13, seed + 1), 0 * v[:, 0], noise(v, 13, seed + 2)], 1)
    B.set_coords(o, v)
    m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = .003; m.offset = 0; B.apply(o, m.name)
    # Band: a flat ribbon.
    rings = []
    for y, g in ((.004, .001), (.004, .0032), (.026, .0032), (.026, .001)):
        q = 1 - .13 * (y / tall) ** 1.5; rings.append(np.stack([c * (a * q + g + .0012), np.full(k, y) + tall * .05 * (y / tall) * s, s * (b * q + g + .0012)], 1))
    band = loft('band', np.array(rings + [rings[0]]), cap=False)
    return o, band

def grid(rows, wrap=True):
    """Quads over a list of rings or rows (n, k, 3); UV by row and column in metres."""
    rows = np.asarray(rows); n, k = rows.shape[:2]; v = rows.reshape(-1, 3); f, uv = [], []
    du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.concatenate([rows, rows[:, :1]], 1) if wrap else rows, axis=1), axis=2).mean(0))]; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rows, axis=0), axis=2).mean(1))]
    for i in range(n - 1):
        for j in range(k if wrap else k - 1):
            f.append([i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j]); uv.append([(du[j], dv[i]), (du[j + 1], dv[i]), (du[j + 1], dv[i + 1]), (du[j], dv[i + 1])])
    return v, f, uv

def dome(a, b, h, k=64, n=18, low=0., power=1., bump=None):
    """Half an egg: x half width a, z half length b, height h, from the rim (low) to the top."""
    t = np.linspace(0, 2 * np.pi, k, endpoint=False); rows = []
    for u in np.linspace(low, 1, n) ** power:
        c, s = np.cos(u * np.pi / 2), np.sin(u * np.pi / 2); c = max(c, .004); p = np.stack([np.cos(t) * a * c, np.full(k, h * s), np.sin(t) * b * c], 1)
        if bump: p = bump(p, t, u)
        rows.append(p)
    return np.array(rows)

def cap(a=.084, b=.110, h=.100):
    """A cloth cap with its peak; origin at the line of the brow, front at +z."""
    t0 = np.linspace(0, 2 * np.pi, 64, endpoint=False)
    crown = dome(a, b, h, bump=lambda p, t, u: p * np.array([1, 1, 1]) * (1 - .012 * np.exp(-((np.abs(((t / (np.pi / 3)) % 1) - .5) - .5) / .04) ** 2))[:, None] + np.outer(.012 * np.maximum(0, np.sin(t)) * u * (1 - u) * 4, [0, .6, .8]))
    rows = []
    for u in np.linspace(0, 1, 10):
        w = np.linspace(-1.12, 1.12, 32); r = u * .072 * np.cos(w / 1.12 * np.pi / 2) ** .42; x, z = np.sin(w) * (a + .001), np.cos(w) * (b + .001)
        rows.append(np.stack([x * (1 + .1 * u), .003 - .020 * u * u - .016 * (np.abs(w) / 1.12) ** 2 * (.3 + .7 * u) * u + .012 * u * (1 - (w / 1.12) ** 2), z + r], 1))
    return grid(crown), grid(rows, False)

def work_helmet():
    a, b, h = .104, .128, .125
    ridge = lambda p, t, u: p * (1 + .035 * np.exp(-(p[:, 0] / .012) ** 2) * (u > .1) + .02 * (np.exp(-((np.abs(p[:, 0]) - .042) / .008) ** 2)) * (u > .15))[:, None]
    shell = dome(a, b, h, n=24, bump=ridge); t = np.linspace(0, 2 * np.pi, 64, endpoint=False); rows = []
    for u in np.linspace(0, 1, 6):
        g = u * (.010 + .034 * np.maximum(0, np.sin(t)) ** 2); rows.append(np.stack([np.cos(t) * (a + g), -.008 * u * np.ones(64) - .006 * u * np.maximum(0, np.sin(t)), np.sin(t) * (b + g)], 1))
    return grid(shell), grid(rows)

def bike_helmet():
    """Shell with long openings; `slot` 0..1 per vertex says where it is open."""
    a, b, h = .098, .137, .108; k, n = 96, 40; t = np.linspace(0, 2 * np.pi, k, endpoint=False); rows, slot = [], []
    for u in np.linspace(0, 1, n):
        c, s = max(np.cos(u * np.pi / 2), .004), np.sin(u * np.pi / 2); x, y, z = np.cos(t) * a * c, np.full(k, h * s), np.sin(t) * b * c
        lat = x / a; o = np.zeros(k)
        for m, w, z0, z1 in ((0, .10, -.05, .125), (.36, .085, -.09, .12), (-.36, .085, -.09, .12), (.68, .07, -.08, .08), (-.68, .07, -.08, .08)):
            for cut in (-.012,):
                o = np.maximum(o, np.clip(1 - ((lat - m * (1 - .1 * z / b)) / w) ** 4, 0, 1) * np.clip((z - z0) / .012, 0, 1) * np.clip((z1 - z) / .012, 0, 1) * np.clip(1 - np.exp(-((z - cut) / .010) ** 2) * 1.3, 0, 1))
        o *= np.clip((u - .12) / .06, 0, 1); d = 1 - .19 * np.clip(o * 1.5, 0, 1); tail = np.maximum(0, -np.sin(t)) ** 4 * (1 - u) * .012
        rows.append(np.stack([x * d, y * d - .012 * np.maximum(0, -np.sin(t)) * (1 - u) + .014 * np.maximum(0, np.sin(t)) ** 2 * (1 - u), z * d - tail], 1)); slot.append(o)
    rows.insert(0, rows[0] * np.array([.9, 1, .92]) + [0, -.002, 0]); slot.insert(0, np.zeros(k))
    v, f, uv = grid(rows); return v, f, uv, np.array(slot).reshape(-1)

def moto_helmet():
    """Full face: shell with the opening, visor in it. Origin between the eyes, front +z."""
    k, n = 96, 56; t = np.linspace(0, 2 * np.pi, k, endpoint=False); c0 = np.array([0, .012, -.083]); shell, visor = [], []
    def at(y, grow=0):
        u = np.clip(y / .148, -1, 1); r = np.sqrt(np.maximum(0, 1 - np.abs(u) ** 2.3)); low = np.clip((-y - .02) / .12, 0, 1)
        a, b = (.122 + grow) * r, (.146 + grow) * r; a = a * (1 - .10 * low); z = np.sin(t) * b * (1 + .16 * low * np.maximum(0, np.sin(t)) ** 3)
        return np.stack([np.cos(t) * a, np.full(k, y), z], 1)
    for y in np.linspace(-.128, .1479, n): shell.append(at(y))
    v, f, uv = grid(shell); front = lambda p: (np.arctan2(np.abs(p[..., 0]), p[..., 2]) < 1.12) & (p[..., 1] > -.050) & (p[..., 1] < .046) & (p[..., 2] > 0)
    keep_ = [i for i, q in enumerate(f) if not front(v[q].mean(0))]; f, uv = [f[i] for i in keep_], [uv[i] for i in keep_]
    w = np.linspace(-1.2, 1.2, 40)
    for y in np.linspace(-.056, .052, 12):
        p = at(y, .003); a = np.arctan2(p[:, 0], p[:, 2]); o = np.argsort(a); visor.append(np.stack([np.interp(w, a[o], p[o, i]) for i in range(3)], 1))
    V = grid(np.array(visor), False); return (v + c0, f, uv), (V[0] + c0, V[1], V[2])

def ring_at(v, y, bones=None, k=72, grow=0., only=None):
    """Outline of the body at a height (convex enough): radius by angle."""
    q = v[np.abs(v[:, 1] - y) < .012] if only is None else v[(np.abs(v[:, 1] - y) < .012) & only]
    c = (q.min(0) + q.max(0)) / 2; t = np.linspace(0, 2 * np.pi, k, endpoint=False); d = np.stack([np.cos(t), np.sin(t)], 1); r = (d @ (q[:, [0, 2]] - c[[0, 2]]).T).max(1) + grow
    # Support function to points of the outline.
    dr = (np.roll(r, -1) - np.roll(r, 1)) / (2 * (t[1] - t[0])); x = r * np.cos(t) - dr * np.sin(t); z = r * np.sin(t) + dr * np.cos(t); return np.stack([x + c[0], np.full(k, y), z + c[2]], 1)

def skirt(top, length, flare=1.45, n=40):
    c = top.mean(0); rows = []
    for u in np.linspace(0, 1, n): s = 1 + (flare - 1) * u; rows.append(np.stack([c[0] + (top[:, 0] - c[0]) * s, top[:, 1] - length * u, c[2] + (top[:, 2] - c[2]) * (1 + (flare * 1.12 - 1) * u)], 1))
    return grid(np.array(rows))

def bag(size=(.36, .34, .13), n=22, k=64, seed=5):
    """A shopping bag of woven plastic, full, hanging from the origin (the hand); handles over it."""
    w, h, d = size; t = np.linspace(0, 2 * np.pi, k, endpoint=False); rows = []; sg = lambda x, p: np.sign(x) * np.abs(x) ** p
    for u in np.linspace(0, 1, n):
        full = .62 + .5 * np.sin(np.pi * np.clip(u * .8 + .12, 0, 1)); rr = 1 - max(0, (u - .93) / .07) ** 2 * .25; x, z = sg(np.cos(t), .55) * w / 2 * (.97 + .05 * u) * rr, sg(np.sin(t), .7) * d / 2 * full * rr; rows.append(np.stack([x, np.full(k, -.17 - h * u), z], 1))
    rows.append(rows[-1] * np.array([.02, 1, .02])); v, f, uv = grid(rows); v = v + .006 * np.stack([noise(v, 12, seed), 0 * v[:, 0], noise(v, 12, seed + 1)], 1); straps = []
    for z in (-1, 1):
        p = np.array([[-w * .24, -.19, z * d * .33], [-w * .2, -.10, z * d * .22], [-.05, -.014, z * .012], [.05, -.014, z * .012], [w * .2, -.10, z * d * .22], [w * .24, -.19, z * d * .33]]); s = np.linspace(0, 1, 26); x = np.stack([np.interp(s, np.linspace(0, 1, 6), p[:, i]) for i in range(3)], 1)
        straps.append(grid(np.stack([x + [0, 0, .011], x + [0, .003, 0], x - [0, 0, .011]]), False))
    return (v, f, uv), straps

def ribbon(points, width, along):
    """A flat strap through points; `along`: which way its face looks at each point."""
    p, n = np.asarray(points), np.asarray(along); d = np.gradient(p, axis=0); s = np.cross(d, n); s /= np.linalg.norm(s, axis=1, keepdims=True); return grid(np.stack([p + s * width / 2, p, p - s * width / 2]), False)
