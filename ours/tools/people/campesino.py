"""A countryman of about sixty at the edge of the road. Stages are kept in OUT, so one can be made again without the others."""
import os, sys, time
import numpy as np
import human as H, blend as B, garments as G, cloth as K
from pose import Stance
OUT = os.environ.get('PEOPLE_OUT', 'temp/people/out') + '/campesino'
os.makedirs(OUT, exist_ok=True)

FACE = {  # nobody in particular: a broad, lean, weathered face
    'head/head-square': .25, 'cheek/l-cheek-bones-incr': .55, 'cheek/l-cheek-inner-decr': .55, 'cheek/l-cheek-volume-decr': .5,
    'chin/chin-width-incr': .3, 'chin/chin-prominent-incr': .25, 'neck/neck-double-incr': .3}

def body():
    extra = {k: x for k, x in FACE.items() if os.path.exists(f'{H.CORE}/targets/{k}.target.gz') or '/l-' in k}
    v = H.metres(H.shape(1, .80, .52, .58, .3, extra=extra), 1.65)
    return v, H.Rig(v)

def stance(r):
    """Weight on the right leg, the left one a little forward; one hand on a stick, the other hanging."""
    s = Stance(r, (-.038, -.012, 0))
    s.spin('root', [0, 0, 1], -4.5)
    s.spread(['spine05', 'spine04', 'spine03'], [0, 0, 1], 4).spread(['spine03', 'spine02', 'spine01'], [0, 0, 1], 4.5).spread(['spine03', 'spine02', 'spine01'], [1, 0, 0], 11)
    s.spread(['neck01', 'neck02'], [1, 0, 0], 11).spin('head', [1, 0, 0], -17).spin('head', [0, 1, 0], 12).spin('head', [0, 0, 1], -3)
    s.limb('R', [-.112, .078, -.02], [-.15, 0, 1], leg=True).limb('L', [.155, .078, .10], [.35, 0, 1], leg=True)
    s.point('foot.R', [-.25, -.42, 1], 'foot.R', 'foot.R:tail').point('foot.L', [.45, -.42, 1], 'foot.L', 'foot.L:tail')
    s.spin('clavicle.R', [0, 0, 1], 3)
    s.limb('R', [-.235, 1.0, .335], [-.8, -.6, -.4])
    s.hand('R', palm=[1, 0, .25], fingers=[.12, .05, 1])
    s.curl('R', [[55, 62, 40], [60, 65, 40], [64, 65, 40], [66, 62, 40]], (25, 28, 30))
    s.limb('L', [.265, .775, .03], [.55, 0, -1])
    s.hand('L', palm=[-1, 0, -.35], fingers=[-.03, -1, .1])
    s.curl('L', [[16, 22, 12], [22, 27, 14], [28, 31, 17], [32, 35, 19]], (4, 10, 12))
    return s

def body_faces(): return [f for f, g in zip(H.base().faces, H.base().group) if g == 'body']
def keep(**k): np.savez_compressed(f'{OUT}/{k.pop("_name")}.npz', **k)
def load(n): return np.load(f'{OUT}/{n}.npz', allow_pickle=True)
def obj_faces(o): return np.array(B.faces(o), dtype=object)

def boots(v, r, s):
    out = {}
    for side in 'LR':
        a, k, t = s.at(f'foot.{side}'), s.at(f'lowerleg01.{side}'), s.at(f'foot.{side}', True)
        out[side] = G.boot(side, a, k, t)
    return out

def dressed_body(v, r, s):
    """What the clothes lie on: the posed body, subdivided, and the boots."""
    w = r.skin(v, s.world()); o = B.mesh('body', w[:13380], body_faces()); B.subdivide(o, 1); return w, o

def trousers(v, r, s, under):
    obj, _ = H.fit('male_casualsuit03', v); part = G.pieces(obj)[1]
    used, f, uv = G.cut(obj, part); W = G.weights_on(obj, r.W)[used]; p = obj.v[used]
    o = B.mesh('trousers', p, f, uv); n = B.to_o(np.array([x.normal for x in o.data.vertices]))
    # Wider and longer than his jeans were: cloth to spare is what makes folds.
    low = np.clip((.80 - p[:, 1]) / .7, 0, 1)
    p = p + n * (.006 + .007 * low)[:, None]; 
    q = r.skin(p, s.world(), W)
    # The ends are inside the boots.
    for side in 'LR':
        a, k = s.at(f'foot.{side}'), s.at(f'lowerleg01.{side}'); d = (k - a) / np.linalg.norm(k - a)
        me = (p[:, 0] > 0) == (side == 'L'); h = (q - a) @ d; axis = a + h[:, None] * d; rad = q - axis; L = np.linalg.norm(rad, axis=1)
        lim = np.interp(h, [-.05, .02, .12, .21, .27, .30], [.030, .032, .038, .043, .050, .2]); m = me & (L > lim) & (h < .30)
        q[m] = axis[m] + rad[m] / L[m][:, None] * lim[m][:, None]
    B.set_coords(o, q); B.subdivide(o, 2)
    v0 = B.coords(o); pin = np.clip((v0[:, 1] - .885) / .02, 0, 1)
    for side in 'LR':
        a, k = s.at(f'foot.{side}'), s.at(f'lowerleg01.{side}'); pin = np.maximum(pin, ((v0[:, 0] > (a[0] + s.at('foot.' + 'LR'[side == 'L'])[0]) / 2) == (side == 'L')) * np.clip((.300 - v0[:, 1]) / .02, 0, 1))
    f = B.faces(o); cp, cn = under
    v1 = K.drape(v0, f, cp, cn, seconds=1.6, bend=6e-6, grow=1.0, thick=.004, pin=pin, self_dist=.006, friction=.6, damp=4, log=print)
    B.set_coords(o, v1); return o

def shirt(v, r, s, under):
    obj, _ = H.fit('male_casualsuit03', v); part = G.pieces(obj)[0]
    used, f, uv = G.cut(obj, part); W = G.weights_on(obj, r.W)[used]; p = obj.v[used]
    o = B.mesh('shirt', p, f, uv); n = B.to_o(np.array([x.normal for x in o.data.vertices]))
    B.set_coords(o, r.skin(p + n * .004, s.world(), W)); B.subdivide(o, 1); return o

def ruana(s, under):
    c = s.at('neck01'); step = .0125
    p, q, uv = G.square(1.22, 1.14, step, (.085, -.105, .185), c[1] + .03, (c[0], c[2] - .012))
    o = B.mesh('ruana', p, q, None); cp, cn = under
    # Heavy felted wool: few folds, and large.
    opt = dict(rest=uv, bend=7e-7, shear=1.2e-7, thick=.008, self_dist=.012, friction=.8, damp=2.5, air=1.2, log=print)
    p = K.drape(p, q, cp, cn, seconds=3, **opt)
    # He has pushed it back off the hand that holds the stick: the edge lies on the forearm.
    e, w = s.at('lowerarm01.R'), s.at('wrist.R'); d = (w - e) / np.linalg.norm(w - e); L = np.linalg.norm(w - e)
    x = (p - e) @ d; far = np.linalg.norm(p - e - np.outer(x, d), axis=1)
    m = np.clip((x - L * .55) / .03, 0, 1) * np.clip((.17 - far) / .06, 0, 1) * (p[:, 1] > w[1] - .1)
    goal = p.copy(); goal -= np.outer(np.maximum(0, x - L * .45), d); goal[:, 1] += .05 * (m > 0)
    p = K.drape(p, q, cp, cn, seconds=1, target=goal, hold=m * .02, **opt)
    p = K.drape(p, q, cp, cn, seconds=3, **opt)
    B.set_coords(o, p); return o, uv

def hat(s, r, v):
    o, b = G.hat(); top, eye = s.at('head', True), s.at('eye.L')
    M = s.world()['head']; c = (r.head['eye.L'] + r.head['eye.R']) / 2
    base = np.array([0, c[1] + .061, r.head['head'][2] + .010])
    for x in (o, b):
        p = B.coords(x) @ H.turn([1, 0, 0], 1).T @ H.turn([0, 0, 1], 2.5).T + base; B.set_coords(x, np.c_[p, np.ones(len(p))] @ M.T[:, :3])
    return o, b

def wrinkles(h, e):
    """Lines of the forehead, crow's feet, the fold from nose to mouth: metres of depth."""
    x, y, z = h.T; k = 0 * x; a = np.abs(x); line = lambda d, w: -np.exp(-(d / w) ** 2)
    for i, (at, deep) in enumerate(((.027, .0006), (.037, .0009), (.047, .0008), (.057, .0005))):
        k += deep * line(y - e[1] - at - .004 * np.cos(x * 60 + i) - .0015 * np.sin(x * 150 + i * 2), .0016) * np.exp(-(x / .04) ** 4) * (z > e[2] - .02)
    for i, t in enumerate((-.35, -.05, .25, .5)):
        u, w = a - e[0] - .019, y - e[1] + .002; d = w - np.tan(t) * u; k += .0007 * line(d, .0011) * np.clip(u / .004, 0, 1) * np.exp(-(u / .018) ** 2)
    d = a - .017 - .85 * np.maximum(0, e[1] - .034 - y) * .75; k += .0011 * line(d, .0024) * ((y < e[1] - .034) & (y > e[1] - .078)) * (z > e[2] - .02)
    for t in (-.0055, .0055): k += .0008 * line(x - t - .06 * (y - e[1] - .02), .0013) * np.exp(-((y - e[1] - .017) / .009) ** 2) * (z > e[2])
    return k

def finish(v, r, s, w, bt, out):
    import assemble as A, paint as P, finish as F
    G_ = s.world(); M = G_['head']; put = lambda p: np.c_[p, np.ones(len(p))] @ M.T[:, :3]; e = r.head['eye.L']; parts = []
    skin = P.Skin({'old_asian_male': .55, 'old_african_male': .45}, 0xae9486, grey=.55, stubble=.34, tache=.85, brow=1, hair=0x3a332d)
    neck = r.head['neck01']; body = F.skin_part(v, w, r, skin, lambda h: h[:, 1] > neck[1] - .10, brow=.8, lines=wrinkles); parts.append(body)
    parts.append(F.eyes_part(v, w, r, s, P.eye()))
    Wb = A.merged(r, r.W)[:13380]; near = lambda q, k=6: G.nearest(q, w[:13380], Wb, k)
    # Moustache: rows from the nose to the lip, combed down and out.
    from mathutils.bvhtree import BVHTree
    home = B.mesh('home', v[:13380], body_faces()); B.subdivide(home, 1); T = BVHTree.FromPolygons([tuple(q) for q in B.coords(home)], [tuple(f) for f in B.faces(home)])
    rng = np.random.default_rng(4); roots, nn, dd = [], [], []
    for _ in range(110):
        x = rng.uniform(-1, 1); y = e[1] - .0545 - .0115 * rng.random() - .012 * abs(x) ** 2.2; hit = T.ray_cast((x * .027, y, e[2] + .2), (0, 0, -1))
        if hit[0] is None: continue
        roots.append(np.array(hit[0])); nn.append(np.array(hit[1]) * (1 if hit[1][2] > 0 else -1)); dd.append(np.array([.75 * x, -1, .12]))
    order = np.argsort([q[1] for q in roots]); roots, nn, dd = (np.array(a)[order] for a in (roots, nn, dd))
    turnM = lambda q: q @ M[:3, :3].T
    parts.append(F.tufts('moustache', put(roots), turnM(nn), turnM(dd), np.linspace(.013, .0095, len(roots)), .010, P.strands(0x5c5149, grey=.5, n=20, fine=.014, wave=.2), lift=.42, bow=.42, dense=9))
    # Grey hair below the hat: temples and neck.
    roots, nn, dd = [], [], []
    for a in np.linspace(-1, 1, 110):
        t = a * np.pi * .60; d = np.array([np.sin(t), 0, -np.cos(t)])
        for y in (.050, .038, .026, .014, .002, -.012):
            if abs(a) > .82 and y < .0: continue
            if .52 < abs(a) < .78 and y < .012: continue     # the ears
            c = np.array([0, e[1] + y + rng.normal(0, .004), e[2] - .085]); hit = T.ray_cast(tuple(c + d * .25), tuple(-d))
            if hit[0] is None: continue
            n = np.array(hit[1]); n = n if n @ d > 0 else -n; roots.append(np.array(hit[0])); nn.append(n); dd.append(np.array([0, -1, 0]) + .25 * np.array([0, 0, -1]) * (abs(a) > .5))
    parts.append(F.tufts('hair', put(np.array(roots)), turnM(np.array(nn)), turnM(np.array(dd)), 0.021, .015, P.strands(0x4c443e, grey=.55, n=22, seed=90, wave=.25, fine=.013), lift=.05, bow=.2, seed=8, dense=7))
    # Clothes.
    for n in ('shirt', 'trousers', 'ruana'):
        d = load(n); o = B.mesh(n, d['v'], d['f'], None if n == 'ruana' else d['uv'])
        if n == 'ruana':
            uv = d['uv']; Wr = F.spread_weights(near(B.coords(o), 24), B.faces(o), 60); hole = np.abs(np.hypot(uv[:, 0] / .085, (uv[:, 1] - .04) / .145) - 1) * .1
            # The edge is turned in: that is the thickness one sees.
            f = B.faces(o); cnt = {}
            for q in f:
                for i in range(len(q)): a, b = q[i], q[(i + 1) % len(q)]; cnt.setdefault((min(a, b), max(a, b)), []).append((a, b))
            rim = [x[0] for x in cnt.values() if len(x) == 1]; vv, nv = B.coords(o), B.normals(o); ring = sorted({a for q in rim for a in q}); new = {a: len(vv) + i for i, a in enumerate(ring)}
            inward = np.array([uv[a] for a in ring]); mid = vv.copy(); vv = np.concatenate([vv, vv[ring] - nv[ring] * .0085]); cl = np.concatenate([uv, uv[ring] * 1.0]); lip = np.concatenate([np.zeros(len(uv)), np.ones(len(ring))])
            f = f + [[b, a, new[a], new[b]] for a, b in rim]; pu = np.concatenate([uv, inward + np.where(np.abs(np.abs(inward[:, 0]) - .61) < .004, np.sign(inward[:, 0]), 0)[:, None] * [.0085, 0] + np.where(np.abs(np.abs(inward[:, 1]) - .57) < .004, np.sign(inward[:, 1]), 0)[:, None] * [0, .0085]])
            hb = np.hypot(inward[:, 0], inward[:, 1] - .04) < .2; pu[len(uv):][hb] = .04 * np.array([0, 1]) + (inward[hb] - [0, .04]) * .93
            o = B.mesh('ruana', vv, f, [pu[q] for q in f]); B.attributes(o, W=np.concatenate([Wr, Wr[ring]]), cloth=cl, hole=np.concatenate([hole, hole[ring] * 0]), lip=lip); m = B.subdivide(o, 1)
            parts.append(F.from_mesh('ruana', o, B.attribute(o, 'W'), A.WOOL, .75, P.wool(0x786a5c, [('z', .105, .035, 0xc0b6a2), ('z', .16, .012, 0xc0b6a2), ('z', .062, .010, 0x3a332d)], (1.22, 1.14), trim=0x2f2824), 1.5, dict(cloth=B.attribute(o, 'cloth'), hole=B.attribute(o, 'hole'))))
        elif n == 'shirt':
            q = B.coords(o); parts.append(F.from_mesh(n, o, near(q), A.CLOTH, .9, P.cloth(0xb7bcc0, None, f'{H.ASSETS}/clothes/male_casualsuit03/male_casualsuit03_ao.png', worn=.3, mud=.0, relief=.0012), .8))
        else:
            q = B.coords(o); knee = sum(np.exp(-((np.linalg.norm(q - s.at(f'lowerleg01.{k}') - [0, 0, .06], axis=1)) / .07) ** 2) for k in 'LR')
            legs = Wb[:, [i for i, b in enumerate(A.BONES) if b.startswith(('hand', 'fore', 'arm'))]].sum(1) < .01; Wt = G.nearest(q, w[:13380][legs], Wb[legs], 6)
            parts.append(F.from_mesh(n, o, Wt, A.DENIM, .75, P.cloth(0x626a75, None, f'{H.ASSETS}/clothes/male_casualsuit03/male_casualsuit03_ao.png', worn=.7, mud=.55, mudto=.62), 1., dict(rub=knee)))
    for side in 'LR':
        o = B.unwrap(G.join([bt[side][0]], 'boot')); q = B.coords(o); W = near(q); parts.append(F.from_mesh('boot' + side, o, W, A.RUBBER, .7, P.rubber(), .8))
        o = B.unwrap(G.join([bt[side][1]], 'sole')); parts.append(F.from_mesh('sole' + side, o, F.one(len(o.data.vertices), 'foot' + side), A.RUBBER, .5, P.rubber(0x23211e, amount=1.1), .45))
        o = B.unwrap(bt[side][2]); parts.append(F.from_mesh('rim' + side, o, near(B.coords(o)), A.RUBBER, .5, P.rubber(), .4))
    ho, hb = hat(s, r, v); inv = np.linalg.inv(M); base = np.array([0, e[1] + .061, r.head['head'][2] + .010])
    for o, n in ((ho, 'hat'), (hb, 'band')):
        B.unwrap(o); q = B.coords(o); at = (np.c_[q, np.ones(len(q))] @ inv.T[:, :3]) - base; parts.append(F.from_mesh(n, o, F.one(len(q), 'head'), A.FELT, 1.1, P.felt(0x77675a if n == 'hat' else 0x5a524b, band=n == 'band'), 1.2 if n == 'hat' else .5, dict(at=at), flip=n == 'band'))
    # The stick in his hand.
    n, f = s.palm('R'); a = (s.at('finger3-1.R') + s.at('finger3-3.R')) / 2 * .55 + (s.at('finger5-1.R') + s.at('finger5-3.R')) / 2 * .45 + n * .006; foot = np.array([a[0] - .03, 0, a[2] + .05]); d = (a - foot) / np.linalg.norm(a - foot); k = 14; rings = []
    x = np.cross(d, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(d, x); L = np.linalg.norm(a - foot) + .2; t = np.linspace(0, 2 * np.pi, k, endpoint=False)
    for u in np.linspace(0, 1, 40): c = foot + d * L * u + x * .006 * np.sin(u * 7) + y * .005 * np.sin(u * 11 + 1); rr = .0105 + .0035 * u + .001 * np.sin(u * 37); rings.append(c + np.outer(np.cos(t) * rr, x) + np.outer(np.sin(t) * rr, y))
    o = B.unwrap(G.loft('stick', np.array(rings))); q = B.coords(o); parts.append(F.from_mesh('stick', o, F.one(len(q), 'handR'), A.LEATHER, .6, P.wood(), .6, dict(at=np.stack([(q - a) @ x, (q - a) @ d, (q - a) @ y], 1))))
    parts[-1].tint = 3      # may be put down (src/people.js, empty)
    F.make(out, 'campesino', parts, F.skeleton(r, s), dict(tall=1.65, elbows={'R': [-.8, -.6, -.4], 'L': [.55, 0, -1]}))

if __name__ == '__main__':
    stages = sys.argv[1].split(','); t = time.time(); B.reset()
    v, r = body(); s = stance(r); w, bo = dressed_body(v, r, s); bt = boots(v, r, s)
    say = lambda x: print(f'{x} {time.time() - t:.0f}s', flush=True)
    say('body')
    pts = lambda o: (B.coords(o), B.to_o(np.array([x.normal for x in o.data.vertices])))
    over = lambda *m: tuple(np.concatenate(x) for x in zip(*m)); skin = [pts(o) for o in [bo] + [bt[a][0] for a in 'LR']]
    low = skin[0][0][:, 1] < s.at('neck02')[1] - .005; skin[0] = (skin[0][0][low], skin[0][1][low])
    if 'cloth' in stages:
        o = trousers(v, r, s, skin[0]); keep(_name='trousers', v=B.coords(o), f=obj_faces(o), uv=np.array(B.corner_uv(o), dtype=object)); say('trousers')
        sh = shirt(v, r, s, over(*skin)); keep(_name='shirt', v=B.coords(sh), f=obj_faces(sh), uv=np.array(B.corner_uv(sh), dtype=object)); say('shirt')
    if 'ruana' in stages:
        for n in ('trousers', 'shirt'): d = load(n); skin.append(pts(B.mesh(n, d['v'], d['f'])))
        o, uv = ruana(s, over(*skin)); keep(_name='ruana', v=B.coords(o), f=obj_faces(o), uv=uv); say('ruana')
    if 'finish' in stages: finish(v, r, s, w, bt, OUT)
