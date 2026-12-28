"""Parts -> one person: hidden faces off, one atlas, colour + rest-frame normals + shade baked from the dense mesh, 23 bones, four sizes.
Normals are kept in the rest frame, not along the surface: any size of the mesh is lit like the dense one, and no tangents are needed."""
import numpy as np, json
from numba import njit
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
import bpy
import human as H, blend as B
import meshoptimizer as MO
from meshoptimizer import simplifier as MS
import ctypes as ct
_f, _u = ct.POINTER(ct.c_float), ct.POINTER(ct.c_uint)
MS.lib.meshopt_simplifyWithAttributes.argtypes = [_u, _u, ct.c_size_t, _f, ct.c_size_t, ct.c_size_t, _f, ct.c_size_t, _f, ct.c_size_t, ct.POINTER(ct.c_ubyte), ct.c_size_t, ct.c_float, ct.c_uint, _f]

BONES = ['pelvis', 'spine', 'chest', 'head', 'armL', 'armR', 'foreL', 'foreR', 'handL', 'handR', 'thighL', 'thighR', 'calfL', 'calfR', 'footL', 'footR',
         'neck', 'clavL', 'clavR', 'eyeL', 'eyeR', 'lids', 'lidsLow']
def bone_of(k):
    b, s = (k[:-2], k[-1]) if k[-2:] in ('.L', '.R') else (k, '')
    for pre, to in (('upperarm', 'arm'), ('lowerarm', 'fore'), ('wrist', 'hand'), ('metacarpal', 'hand'), ('finger', 'hand'), ('upperleg', 'thigh'), ('lowerleg', 'calf'), ('foot', 'foot'), ('toe', 'foot'), ('clavicle', 'clav'), ('shoulder', 'clav')):
        if b.startswith(pre) and s: return BONES.index(to + s)
    if b == 'eye': return BONES.index('eye' + s)
    if b == 'orbicularis03': return BONES.index('lids')
    if b == 'orbicularis04': return BONES.index('lidsLow')
    if b.startswith('neck'): return 16
    if b in ('root', 'pelvis', 'spine05'): return 0
    if b in ('spine04', 'spine03'): return 1
    if b in ('spine02', 'spine01', 'breast'): return 2
    return 3
LEAD = dict(pelvis='root', spine='spine04', chest='spine02', head='head', arm='upperarm01', fore='lowerarm01', hand='wrist', thigh='upperleg01', calf='lowerleg01', foot='foot', neck='neck01', clav='clavicle', eye='eye')

def merged(r, W): # weights over the 23 bones
    m = np.zeros((W.shape[0], len(BONES)))
    for i, k in enumerate(r.order): m[:, bone_of(k)] += W[:, i]
    return m / np.maximum(m.sum(1, keepdims=True), 1e-9)

class Part:
    """v, f (faces of any size), uv (per corner), W (n x 23), mat: number of the material, dense: texels per metre against the others,
    paint(p): colour, height (m) and roughness for the texels (dict p: pos, nrm, uv, plus what is in `carry`)."""
    def __init__(self, name, v, f, uv, W, mat, dense=1., paint=None, carry=None, normals=None, open=False, simplify=1., keep=False):
        self.name, self.mat, self.dense, self.paint, self.simplify, self.keep = name, mat, dense, paint, simplify, keep
        tri, cuv = [], []
        for q, u in zip(f, uv):
            for i in range(1, len(q) - 1): tri.append((q[0], q[i], q[i + 1])); cuv.append((u[0], u[i], u[i + 1]))
        self.v = np.asarray(v, float); self.t = np.array(tri, int); self.cuv = np.array(cuv, float); self.W = W
        self.n = normals if normals is not None else vertex_normals(self.v, self.t)
        self.carry = carry or {}

def vertex_normals(v, t):
    c = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); n = np.zeros_like(v)
    for k in range(3): np.add.at(n, t[:, k], c)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)

ARMS = [i for i, b in enumerate(BONES) if b[:-1] in ('arm', 'fore', 'hand')]
def of_arm(p): return (p.W[:, ARMS].sum(1) > .5) & (p.name != 'ruana')
BODY = []        # the whole body (finish.skin_part): under clothes only its skin is left out, not its bulk
def scenes(parts, skip=(), body=False):
    """One without the arms, one of the arms alone: they move, so what they cover now is not covered for good."""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    out = []
    for arms in (False, True):
        v = [p.v[p.t[of_arm(p)[p.t].all(1) == arms]] for p in parts + (BODY if body else []) if p.name not in skip]; v = np.concatenate(v)
        if not len(v): v = np.array([[[0, -9, 0], [.001, -9, 0], [0, -9, .001]]])
        s = rs.EmbreeScene(); TriangleMesh(s, v.astype(np.float32)); out.append(s)
    return out
def apart(two, arm, p, n, *a, **k):
    o = np.zeros(len(p))
    for s, m in ((two[0], ~arm), (two[1], arm)):
        if m.any(): o[m] = openness(s, p[m], n[m], *a, **k)[0]
    return o

def scene(parts, skip=()):
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    s = rs.EmbreeScene(); q = [p for p in parts if p.name not in skip]
    TriangleMesh(s, np.concatenate([p.v[p.t] for p in q]).astype(np.float32)); return s

def sphere(n):
    i = np.arange(n) + .5; y = 1 - 2 * i / n; a = np.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - y * y); return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)

def openness(s, p, n, rays=48, far=1.2, up=False, both=False):
    """Share of the sky each point sees (cosine-weighted), and the mean open direction."""
    d = sphere(rays * 2); got = np.zeros(len(p)); w = np.zeros(len(p)); bent = np.zeros((len(p), 3))
    for k in d:
        if up and k[1] < -.55: continue
        c = n @ k
        if both: c = np.abs(c)
        m = np.where(c > .02)[0]
        if not len(m): continue
        o = p[m] + n[m] * .0016 * np.sign(n[m] @ k)[:, None]
        hit = s.run((o + k * .0008).astype(np.float32), np.broadcast_to(k, (len(m), 3)).astype(np.float32), dists=np.full(len(m), far, np.float32), query='OCCLUDED')
        free = hit < 0; got[m] += c[m] * free; w[m] += c[m]; bent[m] += (c[m] * free)[:, None] * k
    return got / np.maximum(w, 1e-9), bent / np.maximum(np.linalg.norm(bent, axis=1, keepdims=True), 1e-9)

def strip_hidden(parts):
    two = scenes(parts); solid = scenes(parts, body=True)
    for p in parts[:]:
        if p.keep: continue
        # Near things only: what a sleeve or a hem covers now may show when he moves.
        o = apart(two, of_arm(p), p.v, p.n, 64, .14 if p.mat == SKIN else .3); seen = o > (.004 if p.mat == SKIN else .025)      # grazing rays pass between two cloths a finger apart
        # The inside of cloth: only where one can look into it, past the body.
        if p.mat != SKIN: seen |= apart(solid, of_arm(p), p.v, -p.n, 64, .7) > .03
        # And two fingers' width further in, for when it moves.
        if seen.any() and not seen.all(): seen |= cKDTree(p.v[seen]).query(p.v)[0] < (.012 if p.mat == SKIN else .022)
        # What lies under something else sinks a little, so that it never breaks through.
        p.v = p.v - p.n * (.006 * np.clip(1 - o / .22, 0, 1))[:, None]
        k = seen[p.t].any(1); print(f'  {p.name}: {k.sum()} of {len(k)} faces seen'); p.t, p.cuv, p.uv0 = p.t[k], p.cuv[k], p.uv0[k]
        if not k.any(): parts.remove(p)

def pack(parts, size, margin=.004):
    """Islands of all parts into one square, by Blender. Leaves p.cuv in 0..1."""
    v, f, uv, own = [], [], [], []
    for i, p in enumerate(parts):
        # Texel density: metres of surface against metres of picture, evened over the part.
        a = p.v[p.t]; area = .5 * np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1).sum()
        q = p.cuv; ua = .5 * np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 1, 1] - q[:, 0, 1]) * (q[:, 2, 0] - q[:, 0, 0])).sum()
        u = q * np.sqrt(area / max(ua, 1e-12)) * p.dense * .2
        # One mesh vertex per different corner of the picture, so that islands stay islands.
        key = np.round(np.c_[np.full(len(u) * 3, i), p.t.reshape(-1), u.reshape(-1, 2) * 1e5]).astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1)
        base = sum(len(x) for x in v); v.append(u.reshape(-1, 2)[first]); f.append(inv.reshape(-1, 3) + base); uv.append(u.reshape(-1, 2)); own += [i] * len(u)
    v = np.concatenate(v); f = np.concatenate(f); uv = np.concatenate(uv)
    m = bpy.data.meshes.new('pack'); m.from_pydata(np.c_[v, np.zeros(len(v))].tolist(), [], f.tolist()); m.update()
    assert len(m.polygons) == len(f), 'faces lost'
    l = m.uv_layers.new(name='u'); l.data.foreach_set('uv', uv.reshape(-1))
    o = bpy.data.objects.new('pack', m); bpy.context.collection.objects.link(o); B.active(o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    a = np.empty(len(m.loops) * 2); m.uv_layers['u'].data.foreach_get('uv', a); a = a.reshape(-1, 3, 2); own = np.array(own)
    for i, p in enumerate(parts): p.cuv = a[own == i]
    used = .5 * np.abs((a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0])).sum()
    bpy.data.objects.remove(o); print(f'  atlas {used * 100:.0f}% used, range {a.min():.3f}..{a.max():.3f}')

@njit(cache=True)
def raster(uv, wide, high, tri, bar):
    for t in range(len(uv)):
        s = uv[t] * np.array([wide, high]); a, b, c = s[0], s[1], s[2]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(d) < 1e-12: continue
        x0, x1 = max(0, int(min(a[0], b[0], c[0]) - 1)), min(wide - 1, int(max(a[0], b[0], c[0]) + 1))
        y0, y1 = max(0, int(min(a[1], b[1], c[1]) - 1)), min(high - 1, int(max(a[1], b[1], c[1]) + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5
                u = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) / d; v = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) / d; w = 1 - u - v
                e = min(u, v, w)
                if e >= -.0001 or (tri[y, x] < 0 and e > -.6 / max(1., abs(d) ** .5)):
                    q = max(u, 0.) + max(v, 0.) + max(w, 0.)
                    tri[y, x] = t; bar[y, x, 0] = max(u, 0.) / q; bar[y, x, 1] = max(v, 0.) / q; bar[y, x, 2] = max(w, 0.) / q

def bake(parts, size, rays=64):
    """size: (wide, high). Returns colour (linear, + alpha), rest normal, shade, roughness as pictures; row 0 is v=0."""
    wide, high = size
    full = np.zeros((high, wide), bool); col = np.zeros((high, wide, 4)); nrm = np.zeros((high, wide, 3)); ao = np.ones((high, wide)); rough = np.full((high, wide), .8)
    skip = [p.name for p in parts if p.mat == HAIR]; s = scene(parts, skip=skip); two = scenes(parts, skip)
    for p in parts:
        tri = np.full((high, wide), -1, np.int64); bar = np.zeros((high, wide, 3)); raster(p.cuv, wide, high, tri, bar)
        m = tri >= 0; t, b = p.t[tri[m]], bar[m]
        mix = lambda a: np.einsum('nk,nk...->n...', b, a[t])
        pos, n = mix(p.v), mix(p.n); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        q = dict(pos=pos, nrm=n, **{k: mix(a) for k, a in p.carry.items()}); q['size'] = size
        o, _ = openness(s, pos, n, rays, .6); o = .4 * o + .6 * apart(two, mix(of_arm(p).astype(float)) > .5, pos, n, rays // 2, .6)
        q['open'] = o; out = p.paint(q)
        c = np.asarray(out['colour'], float); c = np.broadcast_to(c, (len(pos), c.shape[-1]))
        if out.get('height') is not None:
            # Relief: the slope of the height over the surface, from the positions of the neighbouring texels.
            hh = np.zeros((high, wide)); hh[m] = out['height']; P = np.zeros((high, wide, 3)); P[m] = pos; i = nearest_fill(m); hh = hh[tuple(i)]; P = P[tuple(i)]
            dx = lambda a: (np.roll(a, -1, 1) - np.roll(a, 1, 1)) * .5; dy = lambda a: (np.roll(a, -1, 0) - np.roll(a, 1, 0)) * .5
            Px, Py = dx(P)[m], dy(P)[m]; hx, hy = dx(hh)[m], dy(hh)[m]
            r1, r2 = np.cross(Py, n), np.cross(n, Px); det = np.einsum('ij,ij->i', Px, r1); good = np.abs(det) > 1e-12
            g = (hx[:, None] * r1 + hy[:, None] * r2) / np.where(good, det, 1)[:, None]; g[~good] = 0
            L = np.linalg.norm(g, axis=1); g *= np.minimum(1, 1.6 / np.maximum(L, 1e-9))[:, None]
            n = n - g; n /= np.linalg.norm(n, axis=1, keepdims=True)
        col[m, :3] = c[:, :3]; col[m, 3] = c[:, 3] if c.shape[1] > 3 else 1; nrm[m] = n; ao[m] = out.get('shade', o); rough[m] = out.get('rough', .8); full |= m
    i = tuple(nearest_fill(full)); alpha = col[..., 3].copy()
    d = distance_transform_edt(~full)
    col, nrm, ao, rough = col[i], nrm[i], ao[i], rough[i]; col[..., 3] = np.where(full | (d < 6), col[..., 3], 1)
    return col, nrm, ao, rough

def nearest_fill(m): return distance_transform_edt(~m, return_distances=False, return_indices=True)

SKIN, EYE, HAIR, WOOL, CLOTH, DENIM, RUBBER, FELT, LEATHER, METAL, PLASTIC, REFLEX = range(12)

def weld(parts):
    """All parts as one list of vertices: position, uv, part, weights."""
    V, U, W, M, T, N, S, base = [], [], [], [], [], [], [], 0
    for p in parts:
        key = np.round(np.c_[p.t.reshape(-1), p.cuv.reshape(-1, 2) * 65535]).astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); at = p.t.reshape(-1)[first]
        V.append(p.v[at]); U.append(p.cuv.reshape(-1, 2)[first]); W.append(p.W[at]); N.append(p.n[at]); M.append(np.full(len(at), p.mat + 16 * getattr(p, 'tint', 0))); T.append(inv.reshape(-1, 3) + base); S.append((p, len(at), base)); base += len(at)
    return [np.concatenate(x) for x in (V, N, U, W, M)] + [T, S]

def simplify(parts, budget, least=1.):
    """Triangles per part by its share of what the eye sees; each part on its own, so that none is lost."""
    V, N, U, W, M, T, S = weld(parts); out = []; total = {}
    w = np.array([np.sqrt(np.linalg.norm(np.cross(p.v[p.t][:, 1] - p.v[p.t][:, 0], p.v[p.t][:, 2] - p.v[p.t][:, 0]), axis=1).sum()) * p.simplify for p in parts])
    want = np.minimum(budget * w / w.sum(), [len(t) for t in T])
    for _ in range(4): free = want < [len(t) for t in T]; want = np.where(free, want + (budget - want.sum()) * w / max((w * free).sum(), 1e-9), want); want = np.minimum(want, [len(t) for t in T])
    for (p, n, b), t, k in zip(S, T, want):
        idx = (t - b).astype(np.uint32).reshape(-1); v = V[b:b + n].astype(np.float32); at = np.c_[N[b:b + n], W[b:b + n][:, :16]].astype(np.float32)
        dst = np.zeros(len(idx), np.uint32)
        aw = np.array([.35] * 3 + [.12] * 16, np.float32) * (.02 if p.mat != SKIN else .03)
        size = np.ptp(v, axis=0).max()
        if 'card' in p.carry:
            # Cards are not melted: fewer of them, and wider.
            out.append(('cards', p, b, t, max(1, int(k)))); total[p.name] = int(k); continue
        r = MS.simplify_with_attributes(dst, idx, v, at, aw / size, target_index_count=int(k) * 3, target_error=1.)
        if r > k * 3 * 1.25:
            d2 = np.zeros(len(idx), np.uint32); r2 = MS.simplify(d2, idx, v, target_index_count=int(k) * 3, target_error=1.)
            if r2 < r: dst, r = d2, r2
        out.append(dst[:r].reshape(-1, 3).astype(int) + b); total[p.name] = r // 3
    tri = []
    for o in out:
        if isinstance(o, tuple):
            _, p, b, t, k = o; n = p.carry['card'][:, 0].astype(int) if 'card' in p.carry else None
            tri.append(t if k >= len(t) else t[thin(p, k)])
        else: tri.append(o)
    print('  ', total); t = np.concatenate(tri)
    used, inv = np.unique(t, return_inverse=True)
    return V[used], N[used], U[used], W[used], M[used], inv.reshape(-1, 3)

def thin(p, k):
    c = p.carry['card'][p.t[:, 0], 0].astype(int); per = np.bincount(c).max(); n = c.max() + 1; keep_ = max(1, int(k / per)); pick = np.zeros(n, bool); pick[np.linspace(0, n - 1, keep_).astype(int)] = True
    return pick[c]

def export(path, name, levels, joints, info):
    """A small binary: a JSON head, then per size: positions (int16, .1 mm... see scale), uv, bones, weights, extra, triangles."""
    head = dict(name=name, bones=BONES, joints=joints, levels=[], **info); blob = b''
    def put(a):
        nonlocal blob
        while len(blob) % 4: blob += b'\0'
        o = len(blob); blob += a.tobytes(); return o
    for V, N, U, W, M, t in levels:
        idx = t.astype(np.uint32).reshape(-1); o = np.zeros_like(idx); MO.optimize_vertex_cache(o, idx, len(idx), len(V))
        _, first = np.unique(o, return_index=True); order = o[np.sort(first)]; new = np.empty(len(V), np.int64); new[order] = np.arange(len(order)); idx = new[o]; V, U, W, M = V[order], U[order], W[order], M[order]
        # Three weights: the fourth byte says what it is made of and which tint it takes.
        top = np.argsort(-W, 1)[:, :3]; w = np.take_along_axis(W, top, 1); w /= w.sum(1, keepdims=True); q = np.floor(w * 255 + .5).astype(int); q[:, 0] += 255 - q.sum(1)
        head['levels'].append(dict(n=len(V), tris=len(idx) // 3, pos=put(np.round(np.c_[V, np.zeros(len(V))] * 16000).astype('<i2')), uv=put(np.round(np.clip(U, 0, 1) * 65535).astype('<u2')), bone=put(np.c_[top, top[:, :1]].astype('u1')),
                                   weight=put(np.c_[q, M].astype('u1')), index=put(idx.astype('<u2'))))
    h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    open(path, 'wb').write(np.array([0x4e534550, len(h)], '<u4').tobytes() + h + blob); return len(h) + len(blob) + 8
