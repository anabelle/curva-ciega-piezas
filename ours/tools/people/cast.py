"""Who they are. Nobody real: faces are mixtures of shape targets, skins mixtures of the CC0 ones. No brands, no badges."""
import numpy as np
import human as H, blend as B, garments as G, assemble as A, paint as P, finish as F
from person import Kit, SUIT, stand, ride, GRIP, HUB

GREY = 0xd2d2d2                       # clothes that take a tint are painted pale
LIGHT, MID, DARK = {'old_asian_male': .8, 'old_african_male': .2}, {'middleage_asian_male': .6, 'middleage_african_male': .4}, {'old_asian_male': .45, 'old_african_male': .55}
WOMAN = {'middleage_asian_female': .7, 'middleage_african_female': .3}
def rub_knees(k):
    def f(o): q = B.coords(o); return sum(np.exp(-((np.linalg.norm(q - k.s.at(f'lowerleg01.{s}') - [0, 0, .06], axis=1)) / .07) ** 2) for s in 'LR')
    return f
def jeans(k, colour=0x4d5f7c, tint=2, grow=.004, long=.045, hem=False, mud=.12, name='trousers', worn=.8, sim=dict(seconds=1.2, bend=1.5e-5, self_dist=.006, friction=.6, damp=5)):
    p = k.suit(name, 'male_casualsuit03', 1, A.DENIM, P.cloth(colour if not tint else GREY, None, SUIT('male_casualsuit03'), worn=worn, mud=mud, mudto=.3, relief=.0013), grow=lambda p: grow + .007 * np.clip((.8 - p[:, 1]) / .7, 0, 1), level=2, sim=sim, tint=tint, long=long,
                  pin=lambda h, x: (h[:, 1] > h[:, 1].max() - .035) | (hem & (h[:, 1] < h[:, 1].min() + .03)), thick=.003)
    q = p.v; p.carry['rub'] = sum(np.exp(-((np.linalg.norm(q - k.s.at(f'lowerleg01.{s}') - [0, .10, .06], axis=1)) / .11) ** 2) for s in 'LR'); return p
SOFT = dict(seconds=.9, bend=1.5e-5, self_dist=.007, friction=.7, damp=5)
LEATHER_SHOE = dict(colour=0x3a302a)

def wrinkles(deep=1.):
    from campesino import wrinkles as w
    return lambda h, e: w(h, e) * deep

# ---- the woman with the shopping bag
def senora(k):
    k.skin(P.Skin(WOMAN, 0xb79e8e, stubble=0, relief=.0004, detail='old_caucasian_female', hair=0x2b221e, grey=.2), brow='eyebrow010', brows=.75, sleeves=.05, lines=wrinkles(.55), extra=lambda h: (h[:, 1] < .47) & (h[:, 1] > .115)); k.eyes(dark=.5)
    k.shoes('shoes04', colour=0x2f2a28, socks=True)
    k.suit('shirt', 'male_casualsuit03', 0, A.CLOTH, P.cloth(0xcfc6b8, None, SUIT('male_casualsuit03'), mud=0, worn=.2), grow=.003, cut=lambda c: abs(c[0]) < .135, level=1, sim=SOFT, simplify=.6)
    waist = G.ring_at(k.v[:13380], k.r.head['spine04'][1] + .035, grow=.010, only=np.abs(k.v[:13380, 0]) < .21)
    sk = G.skirt(waist, .50, 1.5); rows = sk[0].reshape(40, -1, 3)
    for i in range(3, 40):      # wide enough from the start for both legs
        q = G.ring_at(k.v[:13380], rows[i][0, 1], grow=.012, only=np.abs(k.v[:13380, 0]) < .24); c = rows[i].mean(0); r0 = np.linalg.norm(rows[i] - c, axis=1); d = (rows[i] - c) / r0[:, None]; r1 = np.array([max(((q - c) @ e).max(), 0) for e in d]); rows[i] = c + d * np.maximum(r0, r1)[:, None]
    k.sheet('skirt', G.grid(rows), A.CLOTH, P.cloth(GREY, None, None, worn=.15, mud=.0, relief=.0012), sim=dict(seconds=1.6, bend=2e-6, shear=6e-7, self_dist=.011, friction=.4, damp=3), pin=lambda v, c: v[:, 1] > v[:, 1].max() - .004, tint=2, simplify=1.1, dressed=True)
    # An open cardigan over it.
    k.suit('cardigan', 'male_casualsuit05', 0, A.WOOL, P.cloth(GREY, None, SUIT('male_casualsuit05'), worn=.1, mud=0, relief=.0012), grow=.010, level=1, sim=dict(seconds=1.2, bend=5e-6, self_dist=.009, friction=.7, damp=5), thick=.006, tint=1, simplify=1.2)
    k.hair('ponytail01', 0x51443b, grey=.25, thin=.35)
    n, f = k.s.palm('R'); hand = (k.s.at('finger3-2.R') + k.s.at('finger4-2.R')) / 2; (g, straps) = G.bag()
    turn = H.turn([0, 1, 0], 78)
    def paint(p):
        u = p['cloth']; c = np.broadcast_to(P.hexa(0xd9d4c6), (len(u), 3)); s = u[:, 0] % .09
        for at, wide, col in ((.02, .018, 0x2a6f8f), (.045, .010, 0xb23a35), (.066, .014, 0x2d7d4d)): c = P.mixc(c, P.hexa(col), P.ease(wide / 2, wide / 2 - .001, np.abs(s - at)))
        w = .5 + .5 * np.sin(u[:, 0] * 2 * np.pi / .004) * np.sin(u[:, 1] * 2 * np.pi / .004); return dict(colour=c * (.8 + .25 * w)[:, None] * (.5 + .5 * p['open'])[:, None], height=.0004 * w, rough=.5)
    k.sheet('bag', (g[0] @ turn.T + hand, g[1], g[2]), A.PLASTIC, paint, W='handR', dense=.7, layer=False)
    for i, q in enumerate(straps): k.sheet(f'strap{i}', (q[0] @ turn.T + hand, q[1], q[2]), A.PLASTIC, lambda p: dict(colour=np.broadcast_to(P.hexa(0x2a6f8f), (len(p['pos']), 3)), rough=.5), W='handR', dense=.5, layer=False, level=0, simplify=.3)

# ---- the boy in a football shirt (nobody's)
def muchacho(k):
    k.skin(P.Skin({'young_asian_male': .5, 'young_african_male': .5}, 0xa58b7b, stubble=.12, relief=.0003, hair=0x191412, detail='middleage_asian_male'), brow='eyebrow008', sleeves=.36, dense=2.9); k.eyes()
    k.shoes('shoes05'); jeans(k, grow=.001, mud=.05)
    def jersey(p, c):
        h = p['home']; x, y = h[:, 0], h[:, 1]; side = P.ease(.125, .135, np.abs(x)) * P.ease(1.5, 1.2, np.abs(x) * 10); c = P.mixc(c, P.hexa(0x55585c), P.ease(.018, .015, np.abs(x + .055)) * .9); c = P.mixc(c, P.hexa(0x55585c), P.ease(.018, .015, np.abs(x - .055)) * .9)
        return P.mixc(c, P.hexa(0xf4f4f0), np.maximum(P.ease(.235, .245, np.abs(x)) * P.ease(.275, .265, np.abs(x)), 0))
    k.suit('shirt', 'male_casualsuit06', 0, A.CLOTH, P.cloth(GREY, jersey, None, worn=0, mud=0, relief=0, rough=.6), grow=.011, level=1, sim=dict(seconds=1.4, bend=1.5e-5, self_dist=.007, friction=.5, damp=4), tint=1, long=.03)
    k.hair('short04', 0x3e3833)

# ---- the man of the paddle
def paletero(k):
    k.skin(P.Skin(DARK, 0x9d8373, stubble=.3, tache=0, grey=.1, hair=0x1d1714), brow='eyebrow008', brows=.8, lines=wrinkles(.7)); k.eyes()
    k.shoes('shoes01', colour=0x5a4632); jeans(k, mud=.5, grow=.007)
    k.suit('shirt', 'male_casualsuit03', 0, A.CLOTH, P.cloth(GREY, None, SUIT('male_casualsuit03'), mud=.0, worn=.35), grow=.005, sim=SOFT, tint=1)
    vest(k, 0xc06a38); helmet(k)
def vest(k, colour, grow=.013):
    def paint(p, c, h):
        q = p['home']; x, y = np.abs(q[:, 0]), q[:, 1]; hi = k.r.head['spine01'][1]
        band = np.maximum(P.ease(.027, .025, np.abs(y - hi + .19)), P.ease(.027, .025, np.abs(x - .088)) * (y > hi - .17)); edge = P.ease(.030, .026, band * 0 + np.abs(y - hi + .19)) * 0
        lime = np.maximum(P.ease(.040, .038, np.abs(y - hi + .19)), P.ease(.040, .038, np.abs(x - .088)) * (y > hi - .18)); c = P.mixc(c, P.hexa(0xb4bf3e), lime); zip_ = P.ease(.006, .004, x) * (q[:, 2] > 0); c = P.mixc(c, P.hexa(0x3a3a3a), zip_)
        grid = .5 + .5 * np.sin(q[:, 0] * 2 * np.pi / .003) * np.sin(y * 2 * np.pi / .003); return P.mixc(c, P.hexa(0xa6a8a8) * (.8 + .25 * grid)[:, None], band), h
    neck = k.r.head['neck01'][1]
    k.suit('vest', 'male_casualsuit06', 0, A.REFLEX, P.cloth(colour, None, None, worn=.1, mud=.05, relief=0, extra=paint), grow=grow, cut=lambda c: abs(c[0]) < (.150 if c[1] > k.r.head['upperarm01.L'][1] - .17 else .20) and not (c[2] > 0 and c[1] > neck - .06 - .9 * (.07 - abs(c[0])) and abs(c[0]) < .07), sim=dict(seconds=1., bend=6e-6, self_dist=.008, friction=.6, damp=5), thick=.010, pin=lambda h, x: (h[:, 1] > neck - .085) & (np.abs(h[:, 0]) < .125))
def helmet(k, colour=0xd0ab3c, tint=0):
    shell, brim = G.work_helmet(); at = np.array([0, k.eye[1] + .052, k.eye[2] - .092])
    paint = lambda p: (lambda c, d: dict(colour=P.mixc(c, P.hexa(0x7a6a4a), np.clip(G.noise(p['pos'], 45, 4) - .8, 0, 1) * .25) * (.6 + .4 * p['open'])[:, None], rough=.35))(np.broadcast_to(P.hexa(colour), (len(p['pos']), 3)), 0)
    k.on_head('helmet', shell, A.PLASTIC, paint, at, tilt=4, tint=tint, simplify=1.1); k.on_head('brim', brim, A.PLASTIC, paint, at, tilt=4, tint=tint, simplify=.7)
    beads = [k.head(np.array([[x * .083, k.eye[1] + y, k.eye[2] + z]]))[0] for x, y, z in ((1, .05, -.085), (1.0, -.01, -.075), (.86, -.06, -.055), (.5, -.108, -.03), (0, -.120, -.022), (-.5, -.108, -.03), (-.86, -.06, -.055), (-1.0, -.01, -.075), (-1, .05, -.085))]
    strap(k, beads)
def strap(k, pts, width=.012, colour=0x1b1b1c, name='chinstrap', off=.003):
    """A strap lying on the skin through some points."""
    from mathutils.bvhtree import BVHTree
    from scipy.interpolate import CubicSpline
    q = np.array(pts); s = np.linspace(0, 1, 40); q = CubicSpline(np.linspace(0, 1, len(q)), q)(s); o = B.mesh('t', k.w[:13380], k.faces()); T = BVHTree.FromPolygons([tuple(x) for x in B.coords(o)], [tuple(f) for f in B.faces(o)]); p, n = [], []
    c = k.head(np.array([[0, k.eye[1] - .02, k.eye[2] - .075]]))[0]
    for x in q:
        hit = T.ray_cast(tuple(c), tuple((x - c) / np.linalg.norm(x - c))); h = np.array(hit[0]) if hit[0] is not None else x; d = (x - c) / np.linalg.norm(x - c); p.append(h + d * off if np.linalg.norm(h - c) > .03 else x); n.append(d)
    p = np.array(p); p[1:-1] = (p[:-2] + 2 * p[1:-1] + p[2:]) / 4
    k.sheet(name, G.ribbon(p, width, n), A.CLOTH, lambda t: dict(colour=np.broadcast_to(P.hexa(colour), (len(t['pos']), 3)), rough=.8, shade=np.full(len(t['pos']), .7)), W='head', dense=.6, level=0, simplify=.3, layer=False, keep=True)

# ---- the police officer: olive uniform, no badges
def policia(k):
    k.skin(P.Skin(MID, 0xad9282, stubble=.12, relief=.00032, hair=0x1b1512), brow='eyebrow008', brows=.8, lines=wrinkles(.3)); k.eyes(); k.shoes('shoes03', colour=0x1f1e1e)
    k.suit('uniform', 'male_casualsuit01', 0, A.CLOTH, P.cloth(0x5c6b4a, None, SUIT('male_casualsuit01'), worn=.15, mud=.08, mudto=.2, relief=.0014), grow=.003, level=0, simplify=1.7)
    vest(k, 0xa9b840, grow=.012); capped(k, 0x53613f, 0)
def capped(k, colour=GREY, tint=3, lift=.050, tilt=6):
    crown, peak = G.cap(); at = np.array([0, k.eye[1] + lift, k.eye[2] - .083])
    def paint(p):
        q = p['local']; t = np.arctan2(q[:, 2], q[:, 0]); seam = np.exp(-((np.abs((t / (np.pi / 3)) % 1 - .5) - .5) / .03) ** 2); n = G.noise(p['pos'], 40, 6); m = G.noise(p['pos'], 400, 7, 2); return dict(colour=np.broadcast_to(P.hexa(colour), (len(q), 3)) * ((1 + .08 * n + .1 * m) * (1 - .25 * seam) * (.55 + .45 * P.ease(0, .5, p['open'])))[:, None], height=-.0008 * seam + .0002 * m, rough=.9)
    k.on_head('cap', crown, A.DENIM, paint, at, tilt=tilt, tint=tint, simplify=1.); k.on_head('peak', peak, A.DENIM, paint, at, tilt=tilt, tint=tint, simplify=.7)

# ---- the driver, shirt and jeans
def conductor(k):
    k.skin(P.Skin({'middleage_asian_male': .75, 'middleage_african_male': .25}, 0xb99e8d, stubble=.4, relief=.00032, hair=0x231c19, grey=.12), brow='eyebrow001', brows=.85, sleeves=.05, lines=wrinkles(.35)); k.eyes(); k.shoes('shoes01'); jeans(k, grow=.004)
    k.suit('shirt', 'male_casualsuit03', 0, A.CLOTH, P.cloth(GREY, P.checks(0x8b8f98, .022, .0045), SUIT('male_casualsuit03'), mud=0, worn=.15), grow=.006, sim=SOFT, tint=1); k.hair('short02', 0x4a423c)

# ---- the vendor, with her apron; the tray is a thing of its own (src/paso-view.js)
def vendedora(k):
    k.skin(P.Skin({'old_asian_female': .55, 'old_african_female': .45}, 0xa88d7d, relief=.0004, detail='old_caucasian_female', hair=0x221b18, grey=.15), brow='eyebrow010', brows=.7, sleeves=.05, lines=wrinkles(.6)); k.eyes(); k.shoes('shoes06', colour=0x55504c)
    jeans(k, grow=.006); k.suit('sweater', 'male_casualsuit02', 0, A.WOOL, P.cloth(GREY, None, None, worn=.05, mud=0, relief=0), grow=.008, sim=dict(seconds=1.3, bend=5e-6, self_dist=.008, friction=.6, damp=5), tint=1, long=.02)
    ring = G.ring_at(k.v[:13380], k.r.head['spine04'][1] + .02, grow=.026, only=np.abs(k.v[:13380, 0]) < .22); a = np.arctan2(ring[:, 2] - ring[:, 2].mean(), ring[:, 0] - ring[:, 0].mean()); front = ring[(a > -.15) & (a < np.pi + .15)]
    if len(front) < 10: front = ring
    front = front[np.argsort(-np.arctan2(front[:, 2] - ring[:, 2].mean(), front[:, 0] - ring[:, 0].mean()))]; rows = np.array([front + np.array([0, -.50 * u, .02 * u]) + (front - ring.mean(0)) * [.10 * u, 0, .10 * u] for u in np.linspace(0, 1, 36)])
    k.sheet('apron', G.grid(rows, False), A.CLOTH, P.cloth(0xe2ddd2, None, None, worn=0, mud=.0, relief=0), sim=dict(seconds=1.8, bend=6e-6, self_dist=.009, friction=.5, damp=3), pin=lambda v, c: v[:, 1] > v[:, 1].max() - .004, dressed=True); k.hair('braid01', 0x4a3e36, simplify=1.3, thin=.35, only=lambda c: c[1] < .040 or c[2] < -.175)
    capped(k, GREY, 3)

# ---- on the bicycle
def lycra(k, painter, name, where, grow=.0035, tint=0, simplify=1.3, W=None):
    """What fits like a skin: the body itself, a little further out."""
    b = H.base(); home = k.v[:13380]; m = where(home); fi = [i for i, (f, g) in enumerate(zip(b.faces, b.group)) if g == 'body' and m[f].all()]; ob = type('o', (), dict(v=b.v, faces=b.faces, uvs=b.uvs, vt=b.vt)); used, f, uv = G.cut(ob, fi)
    o = B.even_rim(B.mesh(name, k.w[used], f, uv), 5); n = B.normals(o); q = B.coords(o); q = q + n * (grow(home[used])[:, None] if callable(grow) else grow); B.set_coords(o, q); B.attributes(o, home=home[used], W=k.W[used]); B.subdivide(o, 1); k.layers.append((B.coords(o), B.normals(o)))
    return k.add(name, o, B.attribute(o, 'W'), A.PLASTIC if False else A.CLOTH, .8, painter, simplify, dict(home=B.attribute(o, 'home')), tint)
def rider(k, woman=False):
    r = k.r; hip, neck, sh, kn, an = r.head['root'][1], r.head['neck01'][1], r.head['upperarm01.L'], r.head['lowerleg01.L'][1], r.head['foot.L'][1]; el = r.head['lowerarm01.L']; arm = (el - sh) / np.linalg.norm(el - sh); L = np.linalg.norm(el - sh)
    along = lambda h: (np.abs(h[:, 0]) - sh[0]) * arm[0] + (h[:, 1] - sh[1]) * arm[1] + (h[:, 2] - sh[2]) * arm[2]
    inarm = lambda h: (np.abs(h[:, 0]) > sh[0] - .02) & (h[:, 1] > hip - .02)
    k.skin(P.Skin(WOMAN if woman else LIGHT, 0xbba190 if woman else 0xae9484, stubble=0 if woman else .4, relief=.00022 if woman else .0004, hair=0x211a17, grey=0 if woman else .5, detail='middleage_asian_female' if woman else 'old_caucasian_male'), sleeves=.30, brow='eyebrow010' if woman else 'eyebrow001', brows=.8, lines=None if woman else wrinkles(.8), extra=lambda h: (h[:, 1] < kn + .20) & (h[:, 1] > an + .02), dense=2.6, simplify=2.6); k.eyes()
    folds = lambda p: .0011 * G.noise(p['pos'] * [1, 1.6, 1], 34, 21, 2)
    def shorts(p):
        y = p['home'][:, 1]; c = np.broadcast_to(P.hexa(0x24252a), (len(y), 3)) * (1 + .1 * G.noise(p['pos'], 30, 3))[:, None]; grip = P.ease(.028, .026, y - kn - .125); return dict(colour=P.mixc(c, P.hexa(0x4a4c50), grip) * (.6 + .4 * p['open'])[:, None], height=.5 * folds(p) + .0006 * grip, rough=.55)
    lycra(k, shorts, 'shorts', lambda h: (h[:, 1] < hip + .16) & (h[:, 1] > kn + .125) & ~((np.abs(h[:, 0]) > .24) & (h[:, 1] > hip - .12)), grow=.003)
    def jersey(p):
        h = p['home']; x, y, z = h.T; a = along(h) * inarm(h); c = np.broadcast_to(P.hexa(GREY), (len(y), 3)); n = G.noise(p['pos'], 26, 5); zipper = P.ease(.004, .003, np.abs(x)) * (z > 0); pocket = np.maximum(P.ease(.003, .001, np.abs(y - hip - .185)), P.ease(.0025, .001, np.abs(np.abs(x) - .055)) * (y < hip + .185)) * (z < -.02) * (np.abs(x) < .16)
        collar = P.ease(neck - .012, neck - .008, y - .25 * np.maximum(0, -z)); c = P.mixc(c, P.hexa(0x3a3b3e), np.clip(zipper + .6 * pocket, 0, 1)); return dict(colour=c * ((1 + .05 * n) * (.55 + .45 * P.ease(0, .5, p['open'])))[:, None], height=1.5 * folds(p) - .001 * pocket - .0006 * zipper + .001 * collar, rough=.6)
    def loose(h): return .005 + .010 * np.exp(-((h[:, 1] - hip - .16) / .07) ** 2) * (h[:, 2] < .05) + .004 * inarm(h) * (along(h) > L * .45)
    lycra(k, jersey, 'jersey', lambda h: (h[:, 1] > hip + .10) & (h[:, 1] < neck + .022) & ~(inarm(h) & (along(h) > L * .70)), grow=loose, tint=1, simplify=1.6)
    def band(p):
        a = along(p['home']) / L; return dict(colour=np.broadcast_to(P.hexa(GREY), (len(a), 3)) * (.7 + .3 * p['open'])[:, None], rough=.6)
    lycra(k, band, 'band', lambda h: inarm(h) & (along(h) > L * .50) & (along(h) < L * .74) & (np.abs(h[:, 0]) > sh[0]), grow=.0115, tint=2, simplify=.5)
    # Fingerless gloves.
    w = r.head['wrist.L']; f3 = r.head['finger3-1.L']; hd = (f3 - w) / np.linalg.norm(f3 - w); al = lambda h: (np.abs(h[:, 0]) - w[0]) * hd[0] + (h[:, 1] - w[1]) * hd[1] + (h[:, 2] - w[2]) * hd[2]
    lycra(k, lambda p: dict(colour=np.broadcast_to(P.hexa(0x2a2b2e), (len(p['pos']), 3)) * (1 + .15 * G.noise(p['pos'], 60, 8))[:, None] * (.6 + .4 * p['open'])[:, None], height=.0005 * G.noise(p['pos'], 120, 9), rough=.8), 'gloves', lambda h: (np.abs(h[:, 0]) > w[0] - .05) & (al(h) > -.02) & (al(h) < np.linalg.norm(f3 - w) + .022) & (np.linalg.norm(np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1) - w, axis=1) < .16), grow=.0022, simplify=.8)
    k.shoes('shoes02', painter=None, colour=0xdcdcda, simplify=1., socks=True)
    v, f, uv, slot = G.bike_helmet(); at = np.array([0, k.eye[1] + .036, k.eye[2] - .088])
    def shell(p): s = np.clip(p['slot'], 0, 1); c = np.broadcast_to(P.hexa(GREY), (len(s), 3)); rim = P.ease(.010, .007, p['local'][:, 1]); return dict(colour=P.mixc(P.mixc(c, P.hexa(0x1c1c1e), rim), P.hexa(0x050506), P.ease(.25, .5, s)) * (.6 + .4 * p['open'])[:, None], rough=.35, shade=p['open'] * (1 - .8 * s))
    k.on_head('helmet', (v, f, uv), A.PLASTIC, shell, at, tilt=7, tint=3, simplify=1.7, carry=dict(slot=slot))
    e = k.eye; on = lambda q: [k.head(np.array([[x, e[1] + y, e[2] + z]]))[0] for x, y, z in q]
    for s in (1, -1): strap(k, on([(s * .082, .036, -.045), (s * .080, -.02, -.055), (s * .072, -.065, -.055), (s * .045, -.112, -.035), (0, -.124, -.020)]), .010, name=f'strapA{s}'); strap(k, on([(s * .080, .030, -.115), (s * .080, -.02, -.095), (s * .072, -.065, -.055)]), .010, name=f'strapB{s}')
    # Glasses: one curved dark lens and its arms.
    a = np.linspace(-1.02, 1.02, 34); rows = [np.stack([np.sin(a) * .074 * (1 - .02 * j), .010 - .034 * u - .010 * np.abs(a) ** 2 * (u - .4) + .010 * np.exp(-(a / .16) ** 2) * (u > .8), np.cos(a) * .066 - .030 - .004 * u], 1) for j, u in enumerate(np.linspace(0, 1, 7))]
    k.on_head('lens', G.grid(np.array(rows), False), A.EYE, lambda p: dict(colour=np.broadcast_to(P.hexa(0x17120f), (len(p['pos']), 3)), rough=.1, shade=np.ones(len(p['pos']))), e * [0, 1, 1] + [0, .002, 0], keep=True, simplify=.8)
    for s in (1, -1): strap(k, on([(s * .068, .006, -.004), (s * .078, .006, -.045), (s * .082, .004, -.085)]), .005, 0x202022, f'arm{s}')
    if woman: k.hair('ponytail01', 0x54433a, only=lambda c: c[2] < -.10 and c[1] < .03, simplify=1.)
def ciclista(k): rider(k)
def ciclista_mujer(k): rider(k, True)

# ---- the courier
def mensajero(k):
    k.parts.append(gloves(k)); jeans(k, grow=.003, mud=.15, long=-.02, hem=True); k.shoes('shoes01', colour=0x3a3430)
    def tape(p, c, h):
        q = p['home']; hi = k.r.head['spine01'][1]; b = P.ease(.014, .012, np.abs(q[:, 1] - hi + .13)) * (np.abs(q[:, 0]) < .2); arm = P.ease(.014, .012, np.abs(np.abs(q[:, 0]) - .30)); return P.mixc(c, P.hexa(0xe8eaea), np.maximum(b, arm)), h
    k.suit('jacket', 'male_casualsuit05', 0, A.PLASTIC, P.cloth(GREY, None, SUIT('male_casualsuit05'), worn=.1, mud=.05, relief=.0016, rough=.6, extra=tape), grow=.008, level=1, sim=dict(seconds=.8, bend=4e-6, self_dist=.009, friction=.7, damp=6), thick=.007, tint=1, simplify=1.5)
    k.suit('collar', 'male_casualsuit05', 3, A.CLOTH, P.cloth(0x3a3c42, None, None, worn=0, mud=0), grow=.004, simplify=.5)
    neck = k.r.head['neck01'][1]; k.skin(P.Skin(MID, 0xad9282), collar=.05, hands='', sleeves=-1, dense=1., simplify=.7, brows=0)
    shell, visor = G.moto_helmet(); at = np.array([0, k.eye[1] - .004, k.eye[2] + .004])
    def paint(p): y = p['local'][:, 1]; x = p['local'][:, 0]; c = np.broadcast_to(P.hexa(GREY), (len(y), 3)); s = P.ease(.020, .018, np.abs(x)) * (y > .05); c = P.mixc(c, P.hexa(0x6a6c70), s); rim = P.ease(-.122, -.126, y); return dict(colour=P.mixc(c, P.hexa(0x111112), rim), rough=.2)
    k.on_head('shell', shell, A.PLASTIC, paint, at, tint=3, simplify=1.5); k.on_head('visor', visor, A.EYE, lambda p: dict(colour=np.broadcast_to(P.hexa(0x14161a), (len(p['pos']), 3)), rough=.05, shade=np.ones(len(p['pos']))), at, keep=True, simplify=.9)
def gloves(k, colour=0x26262a):
    n = len(k.parts); w = k.r.head['wrist.L']; lycra(k, lambda p: dict(colour=np.broadcast_to(P.hexa(colour), (len(p['pos']), 3)) * (1 + .2 * G.noise(p['pos'], 60, 8))[:, None] * (.55 + .45 * p['open'])[:, None], height=.0008 * G.noise(p['pos'], 110, 9), rough=.7), 'gloves', lambda h: (np.linalg.norm(np.stack([np.abs(h[:, 0]), h[:, 1], h[:, 2]], 1) - w, axis=1) < .30) & (np.abs(h[:, 0]) > w[0] - .07), grow=.003, simplify=1.5)
    return k.parts.pop(n)

# ---- the other farmer: sweater, cap, rubber boots
def finquero(k):
    k.skin(P.Skin(DARK, 0x9a806f, stubble=.6, relief=.00055, hair=0x1d1714, grey=.35), brow='eyebrow009', brows=.85, sleeves=.05, lines=wrinkles(.9)); k.eyes()
    for side in 'LR':
        a, kn, t = k.s.at(f'foot.{side}'), k.s.at(f'lowerleg01.{side}'), k.s.at(f'foot.{side}', True); up, sole, rim = G.boot(side, a, kn, t); k.layers.append((B.coords(up), B.normals(up)))
        o = B.unwrap(G.join([up], 'boot')); k.add('boot' + side, o, k.near(B.coords(o)), A.RUBBER, .6, P.rubber(), .8); o = B.unwrap(sole); k.add('sole' + side, o, F.one(len(o.data.vertices), 'foot' + side), A.RUBBER, .4, P.rubber(0x3a352c, amount=1.1), .4)
    jeans(k, mud=.6, grow=.009, worn=.6)
    k.suit('shirt', 'male_casualsuit03', 0, A.CLOTH, P.cloth(0xb9c0c4, P.checks(0x7a5148, .018, .004), SUIT('male_casualsuit03'), mud=0), grow=.003, cut=lambda c: abs(c[0]) < .13 and c[1] > k.r.head['spine01'][1] - .02, simplify=.4)
    k.suit('sweater', 'male_casualsuit02', 0, A.WOOL, P.cloth(GREY, None, None, worn=.1, mud=.05, mudto=1., relief=0), grow=.011, sim=dict(seconds=1.3, bend=4e-6, self_dist=.008, friction=.6, damp=5), tint=1, long=.02, thick=.007); capped(k, GREY, 3)

phone = dict(R=dict(at=[-.13, 1.18, .27], pole=[-.6, -1, -.3], palm=[.35, .25, -1], fingers=[.35, .95, .15], curl=[[25, 45, 30]] * 4, thumb=(20, 20, 20)))
tray = {s: dict(at=[.17 * q, .985, .30], pole=[.8 * q, -.8, -.6], palm=[0, 1, 0], fingers=[-.15 * q, .05, 1], curl=[[25, 40, 25]] * 4, thumb=(10, 15, 15)) for s, q in (('L', 1), ('R', -1))}
pole = dict(R=dict(at=[-.24, 1.10, .30], pole=[-.8, -.7, -.3], palm=[1, 0, .1], fingers=[.1, .1, 1], curl=GRIP, thumb=(25, 28, 30)))
hips = dict(L=dict(at=[.225, .99, -.01], pole=[1, -.1, -.5], palm=[-.9, -.3, .25], fingers=[-.25, -.35, .9], curl=[[25, 30, 15]] * 4, thumb=(0, 5, 5)))
CAST = {
 'senora': dict(body=dict(male=0, age=.74, muscle=.4, weight=.72, height=.35, race={'caucasian': .4, 'asian': .45, 'african': .15}), tall=1.56, face={'mouth/mouth-angles-up': .35, 'cheek/l-cheek-volume-incr': .4, 'nose/nose-width2-incr': .3, 'chin/chin-width-incr': .2}, stance=stand(True, 6, 5, (-4, 10, 2), hands=dict(R=dict(at=[-.265, .745, .03], pole=[-.5, 0, -1], palm=[1, 0, -.2], fingers=[0, -1, .1], curl=[[60, 70, 40]] * 4, thumb=(15, 20, 20)))), dress=senora, role='public', voice='woman', tints={'1': [0x7a4a5e, 0x4f6f6a, 0x8a6a48, 0x59607c, 0x9b5a4a], '2': [0x3b3a44, 0x4b3f3a, 0x2f3f4c, 0x57504a]}),
 'muchacho': dict(body=dict(male=1, age=.47, muscle=.5, weight=.4, height=.55, race={'caucasian': .35, 'asian': .35, 'african': .3}), tall=1.72, face={'mouth/mouth-angles-up': .35, 'nose/nose-width2-incr': .35, 'mouth/mouth-lowerlip-volume-incr': .3}, stance=stand(False, -8, 2, (-3, -10, 2)), dress=muchacho, role='public', voice='young', tints={'1': [0xc7a51e, 0x2f62a8, 0xb23028, 0x2f8350, 0xe6e6e2], '2': [0x56698a, 0x33405a, 0x3a3b40, 0x7a88a0]}),
 'paletero': dict(body=dict(male=1, age=.68, muscle=.6, weight=.6, height=.42, race={'caucasian': .3, 'asian': .4, 'african': .3}), tall=1.68, face={'mouth/mouth-angles-up': .35, 'head/head-square': .4, 'nose/nose-hump-incr': .3, 'nose/nose-width3-incr': .4}, stance=stand(True, 4, 5, (-4, 4, 0), hands=pole), dress=paletero, role='crew', tints={'1': [0x4a5f86, 0x8a8f94, 0x6b7a58], '2': [0x3b4a66, 0x4c4a46]}),
 'policia': dict(body=dict(male=1, age=.58, muscle=.62, weight=.5, height=.55, race={'caucasian': .45, 'asian': .35, 'african': .2}), tall=1.73, face={'mouth/mouth-angles-up': .35, 'chin/chin-prominent-incr': .3, 'head/head-rectangular': .3}, stance=stand(False, 5, 1, (-2, 6, 0)), dress=policia, role='police'),
 'conductor': dict(body=dict(male=1, age=.64, muscle=.48, weight=.70, height=.45, race={'caucasian': .6, 'asian': .3, 'african': .1}), tall=1.70, face={'mouth/mouth-angles-up': .35, 'head/head-round': .4, 'stomach/stomach-pregnant-incr': .35, 'cheek/l-cheek-volume-incr': .4}, stance=stand(True, 8, 4, (-2, 8, 2)), dress=conductor, role='public', tints={'1': [0x8fb2cf, 0xd9d6cc, 0xb67d6c, 0x7f9a7c, 0x93a0c0], '2': [0x4a5d80, 0x2f3b55, 0x5a5348]}),
 'vendedora': dict(body=dict(male=0, age=.66, muscle=.5, weight=.62, height=.3, race={'caucasian': .3, 'asian': .4, 'african': .3}), tall=1.55, face={'mouth/mouth-angles-up': .35, 'cheek/l-cheek-bones-incr': .4, 'nose/nose-width3-incr': .35, 'mouth/mouth-lowerlip-volume-incr': .25}, stance=stand(True, 0, 4, (-5, 0, 0), hands=tray), dress=vendedora, role='seller', voice='woman', tints={'1': [0xb04a4e, 0x4a7a8c, 0xc08a3a], '2': [0x3a4560], '3': [0xd8cfae, 0x7a2a2a]}),
 'ciclista': dict(body=dict(male=1, age=.75, muscle=.55, weight=.44, height=.5, race={'caucasian': .5, 'asian': .35, 'african': .15}), tall=1.70, ground=False, face={'mouth/mouth-angles-up': .35, 'cheek/l-cheek-inner-decr': .5, 'cheek/l-cheek-bones-incr': .4, 'nose/nose-hump-incr': .4}, stance=ride([-.33, 1.045], [.62, .98, 1.2, .42], [.43, 1.0, .2], [.86, -.5], [-.35, -1, .55], [1, .35, .02], hub=HUB, palm=lambda q: [-1 * q, -.35, 0]), dress=ciclista, role='cyclist', tints={'1': [0xd0b03a, 0xa83238, 0x3560a0], '2': [0x3560a0, 0xe4e4e4, 0xd0b03a], '3': [0xe8e8e8, 0x2a2a2c]}),
 'ciclista-mujer': dict(body=dict(male=0, age=.52, muscle=.6, weight=.38, height=.5, race={'caucasian': .5, 'asian': .3, 'african': .2}), tall=1.65, ground=False, face={'mouth/mouth-angles-up': .35, 'cheek/l-cheek-bones-incr': .3}, stance=ride([-.33, 1.045], [.62, .98, 1.2, .42], [.43, 1.0, .2], [.86, -.5], [-.35, -1, .55], [1, .35, .02], hub=HUB, palm=lambda q: [-1 * q, -.35, 0]), dress=ciclista_mujer, role='cyclist', voice='woman', tints={'1': [0x3f8fa0, 0xc05a78, 0x6a4a96], '2': [0x2c2c30, 0xe8e8e8], '3': [0xe8e8e8, 0x2a2a2c]}),
 'mensajero': dict(body=dict(male=1, age=.52, muscle=.5, weight=.5, height=.5), tall=1.72, ground=False, face={'mouth/mouth-angles-up': .3}, stance=ride([-.2, .957], [.02, .28, .43, .11], [.245, 1.14, .325], [.92, -.38], [-.45, -.8, .75], [1, .35, .39], foot=[-.13, .415, .195]), dress=mensajero, role='moto', tints={'1': [0x3a3c44, 0x2c3a55, 0x5c2a2c, 0x45503f], '2': [0x3b4a66, 0x33353c, 0x5a6478], '3': [0x2a2b2e, 0xc9ccce, 0x8c2a2c, 0x35507a]}),
 'finquero': dict(body=dict(male=1, age=.70, muscle=.6, weight=.45, height=.4, race={'caucasian': .35, 'asian': .4, 'african': .25}), tall=1.66, face={'mouth/mouth-angles-up': .35, 'cheek/l-cheek-inner-decr': .4, 'nose/nose-scale-vert-incr': .3, 'chin/chin-width-incr': .4}, stance=stand(False, -4, 7, (-6, -6, 0), hands=hips), dress=finquero, role='public', tints={'1': [0x5d6b55, 0x7a5a3f, 0x5a6478, 0x7c7468], '2': [0x4a4e58, 0x57503f], '3': [0x3a4a5c, 0x8c8468, 0x5c2a28]}),
}
