"""The cast: python tools/people/person.py <name> [cloth,finish]. One recipe each; what they share is here."""
import os, sys, time
import numpy as np
import human as H, blend as B, garments as G, cloth as K, assemble as A, paint as P, finish as F
from pose import Stance

SUIT = lambda n: f'{H.ASSETS}/clothes/{n}/{n}_ao.png'
class Kit:
    """Somebody being dressed."""
    def __init__(self, name, spec):
        self.name, self.spec, self.parts = name, spec, []; self.out = os.environ.get('PEOPLE_OUT', 'temp/people/out') + '/' + name; os.makedirs(self.out, exist_ok=True)
        self.v = H.metres(H.shape(extra=spec.get('face'), **spec['body']), spec['tall']); self.r = H.Rig(self.v); self.s = Stance(self.r, spec.get('shift', (0, 0, 0))); spec['stance'](self.s, self.r)
        self.world = self.s.world(); self.w = self.r.skin(self.v, self.world); self.M = self.world['head']; self.eye = self.r.head['eye.L']
        o = B.mesh('body', self.w[:13380], self.faces()); B.subdivide(o, 1); self.layers = [(B.coords(o), B.normals(o))]; self.W = A.merged(self.r, self.r.W)[:13380]
    def faces(self): return [f for f, g in zip(H.base().faces, H.base().group) if g == 'body']
    def head(self, p): return np.c_[p, np.ones(len(p))] @ self.M.T[:, :3]
    def near(self, q, k=6): return G.nearest(q, self.w[:13380], self.W, k)
    def moving(self, seconds=1.):
        """The body going from how clothes are put on, arms and legs apart, into the stance. What lies on it follows."""
        if not hasattr(self, 'film'):
            t = H.triangles(self.faces()); self.film = []
            for k in np.linspace(0, 1, 31):
                w = self.r.skin(self.v, self.step(k))[:13380]; self.film.append((w, A.vertex_normals(w, t)))
        last = self.under()
        def f(t):
            if t > seconds + .05: return last
            x = min(1, t / seconds) * 30; i = min(29, int(x)); a = x - i
            return self.film[i][0] * (1 - a) + self.film[i + 1][0] * a, self.film[min(30, i + (a > .5))][1]
        return f
    def step(self, k):
        e = k * k * (3 - 2 * k); return self.r.pose({b: H.part_of(R, e) for b, R in self.s.turns.items()}, np.asarray(self.s.shift) * e)
    def follow(self, W0, p, seconds=1.): return lambda t: self.r.skin(p, self.step(min(1, t / seconds)), W0)
    def dressing(self, start, W1, pins):
        body, where = self.moving(), self.follow(W1, start); last = where(1.)
        def film(t): v, n = body(t); return v, n, where(t) if pins is not None and t < 1.05 else last
        return body(0), film
    def under(self, low=None):
        v, n = (np.concatenate(x) for x in zip(*self.layers))
        if low: m = v[:, 1] < low; v, n = v[m], n[m]
        return v, n
    def add(self, name, o, W, mat, dense, painter, simplify=1., carry=None, tint=0, flip=False, layer=None, keep=False):
        p = F.from_mesh(name, o, W, mat, dense, painter, simplify, carry, keep, flip); p.tint = tint; self.parts.append(p); return p
    def suit(self, name, suit, piece, mat, painter, grow=.004, level=1, sim=None, cut=None, tint=0, dense=.8, simplify=1., pin=None, thick=.004, long=0., again=False, kind='clothes'):
        """A piece of a CC0 suit, fitted, put into the stance and draped."""
        obj, _ = H.fit(suit, self.v, kind); used, f, uv = G.cut(obj, G.pieces(obj)[piece]); W0 = G.weights_on(obj, self.r.W)[used]; p = obj.v[used]; o = B.mesh(name, p, f, uv); n = B.normals(o); g = grow(p) if callable(grow) else grow
        q = p + n * np.reshape(g, (-1, 1)) if np.ndim(g) else p + n * g
        if long: y0 = p[:, 1].max(); q[:, 1] = np.where(q[:, 1] < y0 - .25, q[:, 1] - long * np.clip((y0 - .25 - p[:, 1]) / .2, 0, 1), q[:, 1])
        B.attributes(o, home=p); B.set_coords(o, q); B.subdivide(o, level)
        if cut is not None: B.trim(o, cut)
        home = B.attribute(o, 'home'); start = B.coords(o); W1 = G.nearest(home, p, W0, 3); file = f'{self.out}/{name}.npy'
        if sim:
            if again or not os.path.exists(file):
                pins = None if pin is None else (pin(home, start) > .5).astype(float); first, film = self.dressing(start, W1, pins); s = dict(sim); s['seconds'] = 1.05 + s.get('seconds', 1.)
                np.save(file, K.drape(start, B.faces(o), *first, stitch=K.seams(home, B.faces(o)), pin=pins, thick=thick, moving=film, **s))
            B.set_coords(o, np.load(file)); B.even_rim(o, 4)
        else: B.set_coords(o, self.r.skin(start, self.world, W1))
        self.layers.append((B.coords(o), B.normals(o)))
        q = B.coords(o); part = self.add(name, o, A.merged(self.r, W1), mat, dense, painter, simplify, dict(home=home), tint)      # its own pattern's weights: a hand on the hip does not pull at the sweater
        a = part.v[part.t]; u = part.cuv; area = np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1).sum(); ua = np.abs((u[:, 1, 0] - u[:, 0, 0]) * (u[:, 2, 1] - u[:, 0, 1]) - (u[:, 1, 1] - u[:, 0, 1]) * (u[:, 2, 0] - u[:, 0, 0])).sum(); size = np.sqrt(area / ua)
        part.paint = lambda p: painter({**p, 'metric': p['uv0'] * size}); return part
    def sheet(self, name, g, mat, painter, W=None, sim=None, pin=None, tint=0, dense=.8, simplify=1., level=1, again=False, thick=.005, layer=True, keep=False, carry=None, dressed=False):
        """A piece cut here: g = (points, quads, uv in metres)."""
        v, f, uv = g; o = B.mesh(name, v, f, uv); cu = np.zeros((len(v), 2)); 
        for q, u in zip(f, uv): cu[q] = u
        B.attributes(o, cloth=cu, start=v, **(carry or {})); file = f'{self.out}/{name}.npy'
        if sim:
            if again or not os.path.exists(file):
                pins = None if pin is None else pin(v, cu).astype(float)
                if dressed:       # put on the upright body, which then takes its stance
                    first, film = self.dressing(v, G.nearest(v, self.v[:13380], self.r.W[:13380], 6), pins); s = dict(sim); s['seconds'] = 1.05 + s.get('seconds', 1.); np.save(file, K.drape(v, f, *first, pin=pins, thick=thick, moving=film, **s))
                else: np.save(file, K.drape(v, f, *self.under(), pin=pins, thick=thick, **sim))
            B.set_coords(o, np.load(file))
        if len(f) > 500 and not isinstance(W, str):      # cloth looks away from the body
            b = np.concatenate([x[0] for x in self.layers]); n = np.concatenate([x[1] for x in self.layers]); from scipy.spatial import cKDTree; i = cKDTree(b).query(B.coords(o))[1]
            if (B.normals(o) * n[i]).sum(1).mean() < 0: o.data.flip_normals()
        if level: B.subdivide(o, level)
        q = B.coords(o)
        if layer: self.layers.append((q, B.normals(o)))
        W = self.near(q, 12) if W is None else F.one(len(q), W) if isinstance(W, str) else W(q)
        if sim and len(f) > 500: W = F.spread_weights(W, B.faces(o), 25)
        c = dict(cloth=B.attribute(o, 'cloth'), at=B.attribute(o, 'start')); c.update({k: B.attribute(o, k) for k in (carry or {})}); return self.add(name, o, W, mat, dense, painter, simplify, c, tint, keep=keep)
    def on_head(self, name, g, mat, painter, at, tilt=0, side=0, tint=0, dense=1., simplify=1., carry=None, level=0, keep=False):
        """Something worn on the head; `at`: its origin at home."""
        v, f, uv = g
        if len(f) > 40:      # faces look outwards
            n = A.vertex_normals(v, H.triangles(f)); c = v.mean(0) - [0, .03, .02]
            if ((v - c) * n).sum(1).mean() < 0: f, uv = [q[::-1] for q in f], [u[::-1] for u in uv]
        return self.sheet(name, (self.head(v @ H.turn([1, 0, 0], tilt).T @ H.turn([0, 0, 1], side).T + at), f, uv), mat, painter, 'head', tint=tint, dense=dense, simplify=simplify, level=level, keep=keep, carry=dict(local=v, **(carry or {})))
    def skin(self, painter, collar=.10, sleeves=.05, hands='LR', extra=None, brow='eyebrow009', brows=.8, lines=None, dense=3.2, simplify=2.4):
        neck = self.r.head['neck01']; p = F.skin_part(self.v, self.w, self.r, painter, lambda h: (h[:, 1] > neck[1] - collar) & ((np.abs(h[:, 0]) < .074) | (h[:, 1] > neck[1] + .01)), brow=brows, brow_kind=brow, lines=lines, sleeves=sleeves, hands=hands, extra=extra, dense=dense, simplify=simplify); self.parts.append(p); return p
    def eyes(self, **k): self.parts.append(F.eyes_part(self.v, self.w, self.r, self.s, P.eye(**k)))
    def hair(self, kind, colour, size=1., dense=1.4, simplify=1.5, shift=(0, 0, 0), only=None, grey=0., thin=1.):
        obj, _ = H.fit(kind, self.v, 'hair'); d = f'{H.ASSETS}/hair/{kind}'; img = P.picture(next(f'{d}/{f}' for f in sorted(os.listdir(d)) if 'diffuse' in f)); fi = list(range(len(obj.faces)))
        if only: fi = [i for i in fi if only(obj.v[obj.faces[i]].mean(0) - self.eye)]
        used, f, uv = G.cut(obj, fi); c = np.array([0, self.eye[1], self.eye[2] - .08]); q = self.head((obj.v[used] - c) * size + c + shift)
        l = P.lum(img); mean = (l * img[..., 3]).sum() / img[..., 3].sum()
        def paint(p):
            s = P.sample(img, p['uv0']); g = np.clip(s[:, :3] @ [.2126, .7152, .0722] / mean, .3, 3.2); n = G.noise(p['pos'] * [3, .6, 3], 260, 77, 2); g = g * (1 + .45 * n); base = P.mixc(np.broadcast_to(P.hexa(colour), (len(g), 3)), P.hexa(0x9a958e), np.clip(grey + .4 * n, 0, 1) * (grey > 0))
            return dict(colour=np.c_[base * g[:, None] * (.6 + .4 * P.ease(0, .4, p['open']))[:, None], np.clip(s[:, 3] * 1.25 - thin * np.clip(p['edge'], 0, 1) * (.55 + .8 * G.noise(p['pos'] * [4, .5, 4], 300, 78, 2)), 0, 1)], rough=.45, shade=np.clip(.35 + p['open'], 0, 1))
        W = F.one(len(q), 'head'); low = np.clip((self.eye[1] - .10 - obj.v[used][:, 1]) / .1, 0, 1) * .8; W[:, A.BONES.index('head')] -= low; W[:, A.BONES.index('neck' if kind != 'long01' else 'chest')] += low
        o = B.mesh('hair', q, f, uv); e = q - self.head(np.array([[0, self.eye[1] + .062, self.eye[2] + .01]])); near_ = np.exp(-((e[:, 1]) / .016) ** 2) * (np.abs(e[:, 0]) < .075) * (e[:, 2] > -.05)
        rim = {}
        for a in f:
            for i in range(len(a)): z = (min(a[i], a[(i + 1) % len(a)]), max(a[i], a[(i + 1) % len(a)])); rim[z] = rim.get(z, 0) + 1
        ids = np.array(sorted({x for z, c_ in rim.items() if c_ == 1 for x in z}), int); from scipy.spatial import cKDTree; dist = cKDTree(q[ids]).query(q)[0] if len(ids) else np.ones(len(q))
        part = self.add('hair', o, W, A.HAIR, dense, paint, simplify, dict(edge=np.clip(1 - dist / .012, 0, 1) * (obj.v[used][:, 1] > self.eye[1] - .02)), keep=True); return part
    def shoes(self, kind, painter=None, colour=None, mat=None, dense=.8, simplify=.8, tint=0, socks=False):
        obj, _ = H.fit(kind, self.v); W = G.weights_on(obj, self.r.W); q = self.r.skin(obj.v, self.world, W); img = P.picture(f'{H.ASSETS}/clothes/{kind}/{kind}_diffuse.png'); q[:, 1] = np.maximum(q[:, 1], .0) if self.spec.get('ground', True) else q[:, 1]
        def paint(p):
            c = P.sample(img, p['uv0'])[:, :3]
            if colour is not None: g = P.lum(c); c = P.hexa(colour) * np.clip(g / max(1e-3, np.median(g)), .72, 1.3)[:, None]
            c, k = P.dirt(p, c, .07, .5 if self.spec.get('ground', True) else .1); return dict(colour=c * (.55 + .45 * P.ease(0, .5, p['open']))[:, None], height=None, rough=.6)
        for i, side in enumerate(G.pieces(obj)):
            if len(side) < 200 and not socks: continue
            used, f, uv = G.cut(obj, side); o = B.mesh(f'shoe{i}', q[used], f, uv); B.subdivide(o, 1) if len(f) > 200 else None; self.layers.append((B.coords(o), B.normals(o))); self.add(f'shoe{i}', o, self.near(B.coords(o)), mat or A.LEATHER, dense, painter or paint, simplify if len(f) > 200 else .3, tint=tint)
    def finish(self, tints=None, **info):
        F.make(self.out, self.name, self.parts, F.skeleton(self.r, self.s), dict(tall=self.spec['tall'], tints=tints or {}, role=self.spec.get('role', ''), voice=self.spec.get('voice', 'man'), **info))

# ---- stances
def stand(right=True, twist=8, stoop=6, head=(-6, 8, -2), feet=(.09, .125, .08), hands=None, tall=1.):
    """Weight on one leg; both hands hang unless `hands` says where they are."""
    def f(s, r):
        k = 1 if right else -1; A_, B_ = ('R', 'L') if right else ('L', 'R'); h = r.head['foot.L'][1] + .008
        s.shift = np.array([-.03 * k, -.010, 0]); s.spin('root', [0, 0, 1], -4 * k).spin('root', [0, 1, 0], twist * .4)
        s.spread(['spine05', 'spine04', 'spine03'], [0, 0, 1], 3.5 * k).spread(['spine03', 'spine02', 'spine01'], [0, 0, 1], 3.5 * k).spread(['spine03', 'spine02', 'spine01'], [1, 0, 0], stoop).spread(['spine03', 'spine02'], [0, 1, 0], -twist * .5)
        s.spread(['neck01', 'neck02'], [1, 0, 0], stoop * .9).spin('head', [1, 0, 0], head[0] - stoop * .8).spin('head', [0, 1, 0], head[1]).spin('head', [0, 0, 1], head[2])
        s.limb(A_, [-feet[0] * k, h, -.02], [-.2 * k, 0, 1], leg=True).limb(B_, [feet[1] * k, h, feet[2]], [.35 * k, 0, 1], leg=True)
        s.point(f'foot.{A_}', [-.25 * k, -.40, 1], f'foot.{A_}', f'foot.{A_}:tail').point(f'foot.{B_}', [.42 * k, -.40, 1], f'foot.{B_}', f'foot.{B_}:tail')
        for side in 'LR':
            q = 1 if side == 'L' else -1; o = (hands or {}).get(side)
            if o is None: o = dict(at=[.245 * q, .80 * r.head['upperarm01.L'][1] / 1.307 - .02, .04], palm=[-q, 0, -.35], fingers=[-.03 * q, -1, .12])
            s.limb(side, o['at'], o.get('pole', [.5 * q, 0, -1])); s.hand(side, palm=o['palm'], fingers=o['fingers']); s.curl(side, o.get('curl', [[14, 20, 11], [20, 25, 13], [26, 29, 16], [30, 33, 18]]), o.get('thumb', (4, 10, 12)))
    return f
GRIP = [[58, 66, 40], [62, 68, 40], [66, 68, 40], [68, 64, 40]]
def ride(hip, lean, hand, hdir, elbow, knee, foot=None, crank=.35, grip=GRIP, thumb=(20, 25, 25), hub=(0, 0), palm=None):
    """On two wheels, in the numbers of src/cyclist.js: x forward, y up, z to the right."""
    def f(s, r):
        h = (r.head['upperleg01.L'] + r.head['upperleg01.R']) / 2; s.shift = np.array([0, hip[1] - h[1], hip[0] - h[2]]); d = np.degrees; p, sp, ch, hd = lean
        root = r.head['root']; s.spin('root', [1, 0, 0], d(p)); now = (s.at('upperleg01.L') + s.at('upperleg01.R')) / 2; s.shift = s.shift + np.array([0, hip[1], hip[0]]) - [0, now[1], now[2]]
        s.spread(['spine04', 'spine03'], [1, 0, 0], d(sp - p)).spread(['spine02', 'spine01'], [1, 0, 0], d(ch - sp)).spread(['neck01', 'neck02', 'neck03'], [1, 0, 0], d(hd - ch) * .55).spin('head', [1, 0, 0], d(hd - ch) * .45)
        for side in 'LR':
            q = 1 if side == 'L' else -1; i = 0 if side == 'L' else 1
            if foot: at, tilt = [foot[2] * q, foot[1], foot[0]], .12
            else:
                a = -crank + i * np.pi; px, py = hub[1] + np.cos(a) * .17, hub[0] + np.sin(a) * .17; tilt = .42 - .16 * np.sin(a); at = [.105 * q, py + np.sin(tilt) * .13 + .075, px - np.cos(tilt) * .13]
            s.limb(side, at, [knee[2] * q, knee[1], knee[0]], leg=True); t0 = r.tail[f'foot.{side}'] - r.head[f'foot.{side}']; drop = np.degrees(np.arctan2(-t0[1], t0[2])); e = np.radians(drop) + tilt; s.point(f'foot.{side}', [.1 * q, -np.sin(e), np.cos(e)], f'foot.{side}', f'foot.{side}:tail')
            s.limb(side, [hand[2] * q, hand[1], hand[0]], [elbow[2] * q, elbow[1], elbow[0]]); s.hand(side, palm=palm(q) if palm else [-.25 * q, -1, -.1], fingers=[-.05 * q, hdir[1], hdir[0]]); s.curl(side, grip, thumb)
    return f
HUB = (.27, -.095)   # src/props/roadbike.js: height and place of the crank

if __name__ == '__main__':
    import cast
    names = list(cast.CAST) if sys.argv[1] == 'all' else sys.argv[1].split(',')
    for n in names:
        t = time.time(); B.reset(); spec = cast.CAST[n]; k = Kit(n, spec); spec['dress'](k); k.finish(spec.get('tints')); print(f'{n} done in {time.time() - t:.0f} s', flush=True)
