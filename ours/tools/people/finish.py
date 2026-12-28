"""Common to everybody: head and hands as a part, eyes, hair, and turning simulated pieces into parts."""
import numpy as np
import human as H, blend as B, garments as G, assemble as A, paint as P
from scipy.spatial import cKDTree

def skin_part(v, w, r, painter, collar, brow=None, brow_kind='eyebrow009', lines=None, bald=True, ears=1., sleeves=.05, level=2, hands='LR', legs=False, simplify=2.6, dense=3., extra=None):
    """v: body at home (unposed), w: posed. collar(home positions) -> True where the neck shows."""
    A.BODY[:] = [type('Bulk', (), dict(v=w[:13380], t=H.triangles([f for f, g in zip(H.base().faces, H.base().group) if g == 'body']), W=A.merged(r, r.W)[:13380], name='bulk'))()]
    b = H.base(); home = v[:13380]; Wm = A.merged(r, r.W)[:13380]; idx = {n: i for i, n in enumerate(A.BONES)}
    hd = Wm[:, [idx['head'], idx['neck'], idx['eyeL'], idx['eyeR'], idx['lids'], idx['lidsLow']]].sum(1); vis = ((hd > .02) | (home[:, 1] > r.head['spine01'][1])) & collar(home)
    for s in 'LR':
        a, e = r.head[f'wrist.{s}'], r.head[f'lowerarm01.{s}']; d = (a - e) / np.linalg.norm(a - e)
        if s in hands: vis |= ((home - a) @ d > -sleeves) & (np.sign(home[:, 0]) == (1 if s == 'L' else -1)) & (np.linalg.norm(home - a, axis=1) < .24 + sleeves)
    if extra is not None: vis |= extra(home)
    vis &= outside(v)   # not the inside of the mouth
    fi = [i for i, (f, g) in enumerate(zip(b.faces, b.group)) if g == 'body' and vis[f].all()]
    ob = type('o', (), dict(v=b.v, faces=b.faces, uvs=b.uvs, vt=b.vt)); used, f, uv = G.cut(ob, fi)
    o = B.mesh('skin', w[used], f, uv); B.attributes(o, W=Wm[used], home=home[used]); B.subdivide(o, level)
    W, h = B.attribute(o, 'W'), B.attribute(o, 'home'); q = B.coords(o); ff = B.faces(o); cu = B.corner_uv(o)
    head = W[:, [idx['head'], idx['neck'], idx['lids'], idx['lidsLow']]].sum(1) > .5
    eyes = [r.head['eye.L'], r.head['eye.R']]; e = eyes[0]; x, y, z = h.T
    # Places on the face, from the eyes and the middle line (metres).
    blob = lambda c, s: np.exp(-(((h - c) / s) ** 2).sum(1))
    front = z > e[2] - .03
    nose = blob([0, e[1] - .035, e[2] + .04], [.017, .018, .025]); cheek = sum(blob([k * .042, e[1] - .035, e[2] + .005], [.018, .02, .03]) for k in (-1, 1)); ear = sum(blob([k * .08, e[1] - .015, e[2] - .075], [.02, .035, .035]) for k in (-1, 1))
    knuck = np.zeros(len(h))
    for s in 'LR':
        for k in (2, 3, 4, 5):
            for j in (1, 2, 3): knuck += np.exp(-((np.linalg.norm(h - r.head[f'finger{k}-{j}.{s}'], axis=1)) / .011) ** 2)
    red = np.clip(nose + .8 * cheek + ear + .7 * knuck, 0, 1.2)
    lid = np.min([np.linalg.norm(h - c, axis=1) for c in eyes], 0)
    eo, _ = H.fit('low-poly', v, 'eyes'); de, _ = cKDTree(H_dense(eo)).query(h); rim = P.ease(.0032, .0012, de) * front
    beard = P.ease(e[1] - .045, e[1] - .06, y) * P.ease(e[1] - .185, e[1] - .15, y) * P.ease(e[2] - .1, e[2] - .07, z) * head
    beard = np.maximum(beard, 0) * (1 - np.exp(-((np.hypot(x / 1.7, y - (e[1] - .068))) / .011) ** 2))
    scalp = head * np.clip(P.ease(e[1] + .055, e[1] + .075, y + .35 * np.maximum(0, e[2] - .02 - z)) + P.ease(e[2] - .06, e[2] - .08, z) * P.ease(e[1] - .06, e[1] - .035, y) * (1 - ear), 0, 1)
    oily = np.clip(nose + blob([0, e[1] + .04, e[2] + .02], [.04, .02, .03]) + .5 * cheek, 0, 1)
    lip = P.ease(.030, .022, np.abs(x)) * P.ease(e[1] - .078 - .012 * (np.abs(x) / .03) ** 2, e[1] - .072 - .012 * (np.abs(x) / .03) ** 2, y) * P.ease(e[1] - .050 - .010 * (np.abs(x) / .03) ** 2, e[1] - .056 - .010 * (np.abs(x) / .03) ** 2, y) * front
    carry = dict(lip=lip, home=h, red=red, rim=rim, beard=beard, scalp=scalp, oily=oily)
    if lines is not None: carry['lines'] = lines(h, e) * head
    if brow:
        bo, _ = H.fit(brow_kind, v, 'eyebrows'); img = P.picture(f'{H.ASSETS}/eyebrows/{brow_kind}/{brow_kind}.png')[..., 3]
        carry['brow'] = lambda p: project(bo, img, p['home']) * brow
    part = A.Part('skin', q, ff, cu, W, A.SKIN, dense, None, carry, B.normals(o), simplify=simplify)
    part.uv0 = part.cuv.copy()
    def paint(p):
        if callable(carry_brow): p['brow'] = carry_brow(p)
        return painter(p)
    carry_brow = part.carry.pop('brow', None); part.paint = paint
    return part

def outside(v):
    """Points of the whole, closed body that see any of the world: the hollow of the mouth does not."""
    f = [q for q, g in zip(H.base().faces, H.base().group) if g == 'body']; t = H.triangles(f); q = type('P', (), dict(v=v[:13380], t=t, name='b'))(); n = A.vertex_normals(v[:13380], t)
    o, _ = A.openness(A.scene([q]), v[:13380], n, 60, .5); m = o > .06
    g = m.copy(); k = m[t].any(1); g[t[k].ravel()] = True; return g

def H_dense(o):
    v = o.v; t = H.triangles(o.faces); a = v[t]; pts = [v]
    for i, j, k in ((.5, .5, 0), (.5, 0, .5), (0, .5, .5), (.34, .33, .33), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)): pts.append(a[:, 0] * i + a[:, 1] * j + a[:, 2] * k)
    return np.concatenate(pts)

def project(o, img, at, reach=.012):
    """What a card floating before the skin shows at each point of the skin."""
    t, u = [], []
    for f, q in zip(o.faces, o.uvs):
        for i in range(1, len(f) - 1): t.append((f[0], f[i], f[i + 1])); u.append((q[0], q[i], q[i + 1]))
    a = o.v[np.array(t)]; u = o.vt[np.array(u)]; w = np.random.default_rng(0).dirichlet([1, 1, 1], 60)
    p = np.einsum('kj,tjc->tkc', w, a).reshape(-1, 3); q = np.einsum('kj,tjc->tkc', w, u).reshape(-1, 2)
    d, i = cKDTree(p).query(at, k=4); g = 1 / np.maximum(d, 1e-5) ** 2; g /= g.sum(1, keepdims=True)
    return P.sample(img, np.einsum('nk,nkc->nc', g, q[i])) * (d[:, 0] < reach)

def eyes_part(v, w, r, s, painter, dense=4.):
    o, _ = H.fit('low-poly', v, 'eyes'); W = A.merged(r, G.weights_on(o, r.W)); L = o.v[:, 0] > 0
    W[:] = 0; W[L, A.BONES.index('eyeL')] = 1; W[~L, A.BONES.index('eyeR')] = 1
    M = s.world()['head']; q = np.c_[o.v, np.ones(len(o.v))] @ M.T[:, :3]
    uv = [o.vt[u] for u in o.uvs]; p = A.Part('eyes', q, o.faces, uv, W, A.EYE, dense, painter, {}, simplify=6, keep=True); p.uv0 = p.cuv.copy(); return p

def from_mesh(name, o, W, mat, dense, painter, simplify=1., carry=None, keep=False, flip=False):
    if flip: o.data.flip_normals()
    p = A.Part(name, B.coords(o), B.faces(o), B.corner_uv(o), W, mat, dense, painter, carry or {}, B.normals(o), simplify=simplify, keep=keep); p.uv0 = p.cuv.copy(); return p

def one(n, bone): W = np.zeros((n, len(A.BONES))); W[:, A.BONES.index(bone)] = 1; return W

def spread_weights(W, faces, rounds):
    e = np.unique(np.sort(np.array([(f[i], f[(i + 1) % len(f)]) for f in faces for i in range(len(f))]), axis=1), axis=0); n = np.zeros(len(W)); np.add.at(n, e[:, 0], 1); np.add.at(n, e[:, 1], 1)
    for _ in range(rounds):
        s = np.zeros_like(W); np.add.at(s, e[:, 0], W[e[:, 1]]); np.add.at(s, e[:, 1], W[e[:, 0]]); W = .5 * W + .5 * s / n[:, None]
    return W / W.sum(1, keepdims=True)

def tufts(name, roots, normals, ways, length, width, painter, bone='head', patterns=5, lift=.35, seed=3, bow=.3, dense=2.6, mat=A.HAIR):
    """Hair as little curved cards: 2 x 3 points each. A few patterns share the picture."""
    rng = np.random.default_rng(seed); v, f, uv, nn, c2, tu, cd = [], [], [], [], [], [], []
    for i, (p, n, d) in enumerate(zip(roots, normals, ways)):
        L = length[i] if np.ndim(length) else length; wd = width * (.8 + .4 * rng.random())
        d = d - n * (d @ n) * .8; d /= np.linalg.norm(d); a = rng.normal(0, .16); s = np.cross(n, d); d = d * np.cos(a) + s * np.sin(a); s = np.cross(n, d); s = s * np.cos(.5 * a) + n * np.sin(rng.normal(0, .35)); b = len(v)
        for t in (0, .5, 1):
            c = p + d * L * t + n * (lift * L * (t - bow * 2.6 * t * t) + .0006)
            for k in (-1, 1): v.append(c + s * wd * .5 * k * (1 - .25 * t)); nn.append(n + .35 * s * k + .25 * d * t); c2.append(((k + 1) / 2, t)); tu.append(i % patterns); cd.append(i)
        for t in (0, 2): f.append([b + t, b + t + 1, b + t + 3, b + t + 2]); uv.append([(0, t / 2 * L), (wd, t / 2 * L), (wd, (t / 2 + .5) * L), (0, (t / 2 + .5) * L)])
    nn = np.array(nn); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    p = A.Part(name, np.array(v), f, uv, one(len(v), bone), mat, dense, painter, dict(card2=np.array(c2, float), tuft=np.array(tu, float)[:, None], card=np.array(cd, float)[:, None]), nn, keep=True)
    p.uv0 = p.cuv.copy(); p.patterns = patterns; return p

def shrink(a, k=2): return a.reshape(a.shape[0] // k, k, a.shape[1] // k, k, -1).mean((1, 3))

def make(path, name, parts, joints, info, size=(1024, 1364), budgets=(20000, 6500, 1800, 420), cards=(1, .5, 0, 0)):
    from PIL import Image
    A.strip_hidden(parts)
    if __import__('os').environ.get('ONLY') == 'strip': raise SystemExit
    # Cards: only the patterns take room in the picture.
    whole = {}
    for p in parts:
        if 'card' in p.carry: whole[p.name] = (p.t, p.cuv, p.uv0); m = p.carry['card'][p.t[:, 0], 0] < p.patterns; p.t, p.cuv, p.uv0 = p.t[m], p.cuv[m], p.uv0[m]
    # Too wide by a third in the picture's cell: packed as a square, stored as 3 by 4.
    A.pack(parts, size[0])
    def restore():
        for p in parts:
            if p.name in whole and p.t.shape[0] != len(whole[p.name][0]):
                t, _, _ = whole[p.name]; c = p.carry['card'][t[:, 0], 0].astype(int); per = len(p.t) // p.patterns; k = np.arange(len(t)) - np.searchsorted(c, c); p.keep_ = (p.t, p.cuv); p.cuv = p.cuv[(c % p.patterns) * per + k]; p.t = t
    restore()
    levels = []
    for b, k in zip(budgets, cards):
        hold = {}
        q = []
        for p in parts:
            if 'card' in p.carry:
                if not k: continue
                hold[p.name] = (p.t, p.cuv); m = A.thin(p, int(len(p.t) * k)); p.t, p.cuv = p.t[m], p.cuv[m]
            q.append(p)
        levels.append(A.simplify(q, b))
        for p in parts:
            if p.name in hold: p.t, p.cuv = hold[p.name]
    for p in parts:
        if p.name in whole: p.t, p.cuv = p.keep_
    for p in parts:
        # The old picture coordinates go along per texel: baked through unshared corners.
        n = len(p.t); p.full = (p.v, p.t, p.n, p.carry, p.W); i = p.t.reshape(-1)
        p.v, p.n, p.W = p.v[i], p.n[i], p.W[i]; p.carry = {k: np.asarray(a)[i] for k, a in p.carry.items() if a is not None}; p.carry['uv0'] = p.uv0.reshape(-1, 2); p.t = np.arange(n * 3).reshape(-1, 3)
        p.carry = {k: (a[:, 0] if a.ndim == 2 and a.shape[1] == 1 else a) for k, a in p.carry.items()}
    pics = A.bake(parts, size)
    for p in parts:
        p.v, p.t, p.n, p.carry, p.W = p.full
    n = A.export(f'{path}/{name}.person', name, levels, joints, info)
    col, nrm, ao, rough = pics; im = lambda a: Image.fromarray(np.round(np.clip(a, 0, 1) * 255).astype('u1')[::-1])
    im(np.concatenate([P.srgb(col[..., :3]), col[..., 3:]], -1)).save(f'{path}/{name}-colour.png'); im(np.concatenate([nrm * .5 + .5, ao[..., None]], -1)).save(f'{path}/{name}-normal.png')
    print(f'{name}: {n / 1024:.0f} kB, ' + ', '.join(f'{len(l[5])} triangles / {len(l[0])} points' for l in levels)); return levels

def skeleton(r, s):
    """Joints as they are in the baked stance, and the turn each bone has there against the plain upright body."""
    G_ = s.world(); out = {}
    for b in A.BONES:
        if b in ('lids', 'lidsLow'): continue
        side = b[-1] if b[-1] in 'LR' and b[:-1] in A.LEAD else ''; k = A.LEAD[b[:-1] if side else b] + (f'.{side}' if side else '')
        out[b] = dict(home=r.head[k].round(5).tolist(), at=s.at(k, G=G_).round(5).tolist(), turn=G_[k][:3, :3].round(6).reshape(-1).tolist())
    for side in 'LR':
        out['toes' + side] = dict(home=r.tail[f'foot.{side}'].round(5).tolist()); out['knuckle' + side] = dict(home=r.head[f'finger3-1.{side}'].round(5).tolist())
    return out
