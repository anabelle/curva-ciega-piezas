"""Bodies from MakeHuman's CC0 data (base mesh, shape targets, clothes, joint weights). No plugin code: the files are read here.
Everything in metres, y up, facing +z, the person's left at +x: the same rest frame as src/rider.js."""
import gzip, itertools, json, os
import numpy as np

DATA = os.environ.get('PEOPLE_DATA', 'temp/people/x')
CORE = f'{DATA}/mpfb/mpfb2-master/src/mpfb/data'
ASSETS = f'{DATA}/mh'


class Obj:
    def __init__(self, path):
        v, vt, self.faces, self.uvs, self.group = [], [], [], [], []
        g = ''
        for line in open(path, encoding='utf8', errors='replace'):
            s = line.split()
            if not s: continue
            if s[0] == 'v': v.append([float(x) for x in s[1:4]])
            elif s[0] == 'vt': vt.append([float(x) for x in s[1:3]])
            elif s[0] == 'g': g = s[1] if len(s) > 1 else ''
            elif s[0] == 'f':
                q = [w.split('/') for w in s[1:]]
                self.faces.append([int(w[0]) - 1 for w in q])
                self.uvs.append([int(w[1]) - 1 if len(w) > 1 and w[1] else 0 for w in q])
                self.group.append(g)
        self.v, self.vt = np.array(v), np.array(vt) if vt else np.zeros((1, 2))


_base = None
def base():
    global _base
    if _base is None: _base = Obj(f'{CORE}/3dobjs/base.obj')
    return _base


def target(name):
    out = np.zeros_like(base().v)
    for line in gzip.open(f'{CORE}/targets/{name}.target.gz', 'rt'):
        s = line.split()
        if len(s) == 4 and s[0][0] != '#': out[int(s[0])] = [float(x) for x in s[1:]]
    return out


def split(x, low, mid, high):
    """How much of each named shape for a slider of 0..1 with the middle at .5."""
    return {low: max(0, 1 - 2 * x), mid: 1 - abs(2 * x - 1), high: max(0, 2 * x - 1)}


def shape(male=1., age=.7, muscle=.5, weight=.5, height=.5, proportions=.5, race=None, extra=None):
    """Vertices (dm) of a body. age .5 is 25 years, 1 is 90."""
    race = race or {'caucasian': .5, 'asian': .35, 'african': .15}
    v = base().v.copy()
    G, A = {'male': male, 'female': 1 - male}, {'young': 1 - max(0, 2 * age - 1), 'old': max(0, 2 * age - 1)}
    M, W = split(muscle, 'minmuscle', 'averagemuscle', 'maxmuscle'), split(weight, 'minweight', 'averageweight', 'maxweight')
    for (g, a), (b, c) in itertools.product(G.items(), A.items()):
        for r, k in race.items():
            if a * c * k > 0: v += a * c * k * target(f'macrodetails/{r}-{g}-{b}')
        for (m, d), (w, e) in itertools.product(M.items(), W.items()):
            f = a * c * d * e
            if f <= 0: continue
            v += f * target(f'macrodetails/universal-{g}-{b}-{m}-{w}')
            for slider, folder, lo, hi in ((height, 'height', 'minheight', 'maxheight'), (proportions, 'proportions', 'uncommonproportions', 'idealproportions')):
                k = 2 * slider - 1
                if k:
                    p = f'macrodetails/{folder}/{g}-{b}-{m}-{w}-{hi if k > 0 else lo}'
                    if os.path.exists(f'{CORE}/targets/{p}.target.gz'): v += f * abs(k) * target(p)
    for name, k in (extra or {}).items():
        # 'l-' names stand for both sides.
        for n in ([name, name.replace('/l-', '/r-')] if '/l-' in name else [name]): v += k * target(n)
    return v


def metres(v, tall=None):
    """Feet at 0; `tall`: exact height wanted."""
    body = v[:13380]
    v = v - [0, body[:, 1].min(), 0]
    return v * (tall / (body[:, 1].max() - body[:, 1].min()) if tall else .1)


def fit(name, v, kind='clothes'):
    """A piece made for the base mesh, on this body. Returns its Obj with vertices replaced, and the base vertices it hides."""
    d = f'{ASSETS}/{kind}/{name}'
    path = next(f'{d}/{f}' for f in sorted(os.listdir(d)) if f.endswith('.mhclo'))
    scale, verts, hidden, part, obj = {}, [], [], None, None
    for line in open(path, encoding='utf8'):
        s = line.split()
        if not s: part = None; continue
        if s[0] in ('x_scale', 'y_scale', 'z_scale'):
            i = 'xyz'.index(s[0][0]); scale[i] = abs(v[int(s[1]), i] - v[int(s[2]), i]) / float(s[3])
        elif s[0] == 'obj_file': obj = Obj(f'{d}/{s[1]}')
        elif s[0] == 'verts': part = 'v'
        elif s[0] == 'delete_verts': part = 'd'
        elif part == 'v' and s[0].lstrip('-').isdigit(): verts.append([float(x) for x in s])
        elif part == 'd':
            k = 0
            while k < len(s):
                if k + 2 < len(s) and s[k + 1] == '-': hidden += range(int(s[k]), int(s[k + 2]) + 1); k += 3
                else: hidden.append(int(s[k])); k += 1
    sc = np.array([scale.get(i, .1) for i in range(3)])
    out = []
    for q in verts:
        if len(q) == 1: out.append(v[int(q[0])]); continue
        out.append(v[int(q[0])] * q[3] + v[int(q[1])] * q[4] + v[int(q[2])] * q[5] + np.array(q[6:9]) * sc)
    obj.v = np.array(out)
    obj.on = [(np.array(q[:3], int), np.array(q[3:6])) if len(q) > 1 else (np.array([int(q[0])] * 3), np.array([1., 0, 0])) for q in verts]
    return obj, np.array(sorted(set(hidden)), int)


class Rig:
    """The 163 joints of the standard rig on a given body."""
    def __init__(self, v):
        bones = json.load(open(f'{CORE}/rigs/standard/rig.default.json'))
        bones = bones.get('bones', bones)
        cube = {}
        for f, g in zip(base().faces, base().group):
            if g.startswith('joint-'): cube.setdefault(g, set()).update(f)
        def at(e):
            s = e['strategy']
            return v[sorted(cube[e['cube_name']])].mean(0) if s == 'CUBE' else v[e['vertex_index']] if s == 'VERTEX' else v[e['vertex_indices']].mean(0)
        self.head = {k: at(b['head']) for k, b in bones.items()}
        self.tail = {k: at(b['tail']) for k, b in bones.items()}
        self.parent = {k: b['parent'] for k, b in bones.items()}
        self.order = []
        def visit(k):
            if k in self.order: return
            if self.parent[k]: visit(self.parent[k])
            self.order.append(k)
        for k in bones: visit(k)
        self.n = len(v)
        w = json.load(open(f'{CORE}/rigs/standard/weights.default.json'))['weights']
        self.W = np.zeros((len(v), len(self.order)), np.float32)
        for i, k in enumerate(self.order):
            for a, x in w.get(k, []):
                if a < len(v): self.W[a, i] = x
        s = self.W.sum(1, keepdims=True); self.W = np.where(s > 0, self.W / np.maximum(s, 1e-9), 0)
        self.bare = np.where(s[:, 0] == 0)[0]

    def pose(self, turns, shift=(0, 0, 0)):
        """turns: {bone: 3x3 in world axes, applied at its head before those of its parents}. Returns {bone: 4x4}."""
        G = {}
        for k in self.order:
            P = G[self.parent[k]] if self.parent[k] else T(shift)
            G[k] = P @ T(self.head[k]) @ M4(turns[k]) @ T(-self.head[k]) if k in turns else P
        return G

    def skin(self, v, G, W=None):
        W = self.W if W is None else W
        m = np.stack([G[k] for k in self.order])
        h = np.c_[v, np.ones(len(v))]
        out = np.einsum('vb,bij,vj->vi', W, m, h, optimize=True)[:, :3]
        lost = W.sum(1) == 0
        out[lost] = v[lost]
        return out


def T(t):
    m = np.eye(4); m[:3, 3] = t; return m
def M4(r):
    m = np.eye(4); m[:3, :3] = r; return m
def turn(axis, degrees):
    a = np.asarray(axis, float); a = a / np.linalg.norm(a); t = np.radians(degrees); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
def part_of(R, k):
    """A share k of a turn."""
    a = np.arccos(np.clip((np.trace(R) - 1) / 2, -1, 1))
    if a < 1e-6: return np.eye(3)
    return turn([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]], np.degrees(a) * k)
def aim(a, b):
    """Shortest turn that takes direction a to b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); c = np.cross(a, b); s = np.linalg.norm(c)
    return np.eye(3) if s < 1e-9 else turn(c, np.degrees(np.arctan2(s, a @ b)))


def triangles(faces):
    return np.array([t for f in faces for t in ([(f[0], f[i], f[i + 1]) for i in range(1, len(f) - 1)])])
