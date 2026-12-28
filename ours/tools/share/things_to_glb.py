# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "pillow>=11.3"]
# ///
"""The other models of the game as GLB: animals, bikes and rider (src/props/*.js), people (public/models/people.bin), scanned stone (rocks.bin).
Used by models.py. Each function writes one file and answers how many triangles it has."""
import base64, io, json, re, struct
import numpy as np
from PIL import Image
from glb import Glb, linear, normals, unit

b64 = lambda text, key, kind: np.frombuffer(base64.b64decode(re.search(r'\b' + key + r":'([^']+)'", text)[1]), kind)
def props(path):
    t = open(path).read(); p = b64(t, 'pos', '<i2').reshape(-1, 3) / 1000.; return t, p.astype('f4'), b64(t, 'idx', '<u2').reshape(-1, 3).astype(int)
def colours(t): return np.rint(linear(b64(t, 'col', 'u1').reshape(-1, 3) / 255) * 65535).astype('u2')

def beast(src, out, credit, extras):
    # She was written looking at -z.
    t, p, tri = props(src); p = p * np.array([-1, 1, -1], 'f4'); g = Glb(credit, extras); m = g.material('coat', (1, 1, 1), .85)
    g.node('cow', mesh=g.mesh('cow', [(m, tri, {'POSITION': p, 'NORMAL': normals(p, tri), 'COLOR_0': colours(t)})])); g.save(out); return len(tri)

def bike(src, out, credit, extras, paint):
    t, p, tri = props(src); c = colours(t); part = b64(t, 'part', 'u1'); hubs = json.loads(re.search(r'hubs:(\[\[.*?\]\])', t)[1]); g = Glb(credit, extras)
    # Pure magenta marks the panels that take the colour of the bike.
    painted = ((c[:, 0] > 59000) & (c[:, 2] > 59000) & (c[:, 1] < 3300))[tri].all(1); flat = np.full_like(c, 65535); n = normals(p, tri)
    skin = g.material('paint', linear([int(paint[i:i + 2], 16) / 255 for i in (1, 3, 5)]), .35), g.material('metal, rubber and plastic', (1, 1, 1), .5, .2)
    root = g.node(extras['name'])
    for k, name in enumerate(('frame', 'rear wheel', 'front wheel', 'cranks')):
        mine = part[tri[:, 0]] == k
        if not mine.any(): continue
        at = np.array([0, *hubs[k - 1][:2]], 'f4') if k else np.zeros(3, 'f4')
        parts = [(m, tri[mine & (painted == on)], {'POSITION': p - at, 'NORMAL': n, 'COLOR_0': flat if on else c}) for m, on in zip(skin, (True, False)) if (mine & (painted == on)).any()]
        g.node(name, root, mesh=g.mesh(name, parts), translation=[float(round(v, 4)) for v in at.astype(float)])
    g.save(out); return len(tri)

def skeleton(g, root, at, parent, names):
    """Bones without turns of their own: each stands where its joint is. Turning a node turns what hangs from it."""
    node, order = {}, []
    def make(k):
        if k in node: return node[k]
        up = parent.get(k); above = make(up) if up else root
        node[k] = g.node(k, above, translation=[float(round(v, 5)) for v in np.subtract(at[k], at[up] if up else (0, 0, 0))]); return node[k]
    for k in names: order.append(make(k))
    inverse = np.tile(np.eye(4, dtype='f4'), (len(names), 1, 1))
    for i, k in enumerate(names): inverse[i, 3, :3] = -np.asarray(at[k])        # columns, as glTF keeps them
    g.j['skins'] = [{'joints': order, 'inverseBindMatrices': g.array(inverse.reshape(-1, 16)), 'skeleton': order[0]}]
LIMBS = {**{a + s: b + (s if b not in ('chest', 'pelvis') else '') for s in 'LR' for a, b in (('fore', 'arm'), ('hand', 'fore'), ('thigh', 'pelvis'), ('calf', 'thigh'), ('foot', 'calf'))}}

def weights(bone, weight):
    """Shares that add up to 1; a bone with no share is 0, as glTF asks."""
    w = weight.astype('f4'); w = w / np.maximum(w.sum(1, keepdims=True), 1e-6); return np.where(w > 0, bone, 0).astype('u1'), w.astype('f4')

def doll(src, out, credit, extras):
    t, p, tri = props(src); g = Glb(credit, extras); at = {k: v for k, v in json.loads(re.search(r'joints:(\{.*?\}),\s*pos', t, re.S)[1]).items()}
    names = ['pelvis', 'spine', 'chest', 'head', 'armL', 'armR', 'foreL', 'foreR', 'handL', 'handR', 'thighL', 'thighR', 'calfL', 'calfR', 'footL', 'footR']; at['head'] = at['neck']
    bone, w = weights(b64(t, 'bone', 'u1').reshape(-1, 4), b64(t, 'weight', 'u1').reshape(-1, 4)); root = g.node(extras['name'])
    skeleton(g, root, at, {'spine': 'pelvis', 'chest': 'spine', 'head': 'chest', 'armL': 'chest', 'armR': 'chest', **LIMBS}, names)
    m = g.mesh('body', [(g.material('body', (.42, .40, .38), .8), tri, {'POSITION': p, 'NORMAL': normals(p, tri), 'JOINTS_0': bone, 'WEIGHTS_0': w})]); g.node('body', root, mesh=m, skin=0); g.save(out); return len(tri)

def stones(src, outs, credit, extras, first=0):
    b = open(src, 'rb').read(); count, = struct.unpack_from('<I', b, 4); at = 8; meshes = []
    for _ in range(count):
        nv, ni = struct.unpack_from('<2I', b, at); at += 8
        p = np.frombuffer(b, '<f4', nv * 3, at).reshape(-1, 3); at += nv * 12
        n = np.frombuffer(b, 'i1', nv * 4, at).reshape(-1, 4) / 127.; at += nv * 4
        i = np.frombuffer(b, '<u2', ni, at).reshape(-1, 3).astype(int); at += ni * 2 + ni % 2 * 2; meshes.append((p, n, i))
    total = []
    for k, out in enumerate(outs):
        p, n, i = meshes[first + k]; g = Glb(credit, extras); shade = np.clip((.55 + .9 * n[:, 3]) / 1.45, 0, 1)
        m = g.material('sandstone', np.array([.36, .29, .20]) * 1.45, .95)
        g.node('rock', mesh=g.mesh('rock', [(m, i, {'POSITION': p, 'NORMAL': unit(n[:, :3]).astype('f4'), 'COLOR_0': np.repeat(np.rint(shade * 65535).astype('u2')[:, None], 3, 1)})])); g.save(out); total.append(len(i))
    return total

class People:
    KIND = {0: ('skin', .5), 1: ('eyes', .1), 2: ('hair', .5), 6: ('boots', .5), 8: ('leather', .6)}
    PARENT = {'spine': 'pelvis', 'chest': 'spine', 'neck': 'chest', 'head': 'neck', 'clavL': 'chest', 'clavR': 'chest', 'armL': 'clavL', 'armR': 'clavR', 'eyeL': 'head', 'eyeR': 'head', 'lids': 'head', 'lidsLow': 'head', **LIMBS}
    def __init__(self, folder):
        b = open(folder + '/people.bin', 'rb').read(); n, = struct.unpack_from('<I', b, 4); self.at = {k: 8 + n + o for k, o, _ in json.loads(b[8:8 + n])}; self.b = b
        self.names = list(self.at); self.colour, self.normal = [np.asarray(Image.open(f'{folder}/people-{k}.avif').convert('RGBA')) for k in ('colour', 'normal')]
    def write(self, name, out, credit, extras, level=0):
        b, o = self.b, self.at[name]; n, = struct.unpack_from('<I', b, o + 4); head = json.loads(b[o + 8:o + 8 + n]); o += 8 + n; l = head['levels'][level]
        get = lambda k, kind, w, count=l['n']: np.frombuffer(b, kind, count * w, o + l[k]).reshape(-1, w)
        pos = get('pos', '<i2', 4); p = (pos[:, :3] / 16000).astype('f4'); uv = get('uv', '<u2', 2) / 65535.; bone = get('bone', 'u1', 4); wt = get('weight', 'u1', 4); tri = get('index', '<u2', 3, l['tris']).astype(int)
        # His own square of the two pictures of everybody.
        size = self.colour.shape[0]; i = self.names.index(name); x, y = i % 4, i // 4; w = size // 4; top = size - round((y + 1) * size / 3); h = size - round(y * size / 3) - top
        colour, normal = [a[top:top + h, x * w:x * w + w] for a in (self.colour, self.normal)]
        u = np.c_[uv[:, 0] * size - x * w, (1 - uv[:, 1]) * size - top] / [w, h]
        # The normals of the picture are the body's, not the surface's: read at each point they become its normal. Its fourth number is how open to the sky.
        q = np.clip((u * [w, h] - .5).round().astype(int), 0, [w - 1, h - 1]); s = normal[q[:, 1], q[:, 0]]; nrm = unit(s[:, :3] / 127.5 - 1).astype('f4')
        g = Glb(credit, extras); png = io.BytesIO(); Image.fromarray(colour).save(png, 'PNG', optimize=True); sky = io.BytesIO(); Image.fromarray(np.dstack([normal[..., 3], np.full((h, w), 255, 'u1'), np.zeros((h, w), 'u1')])).save(sky, 'JPEG', quality=88)
        base, open_ = g.texture(png.getvalue(), 'image/png'), g.texture(sky.getvalue(), 'image/jpeg')
        about = wt[:, 3]; code = about[tri[:, 0]]; joints, share = weights(np.c_[bone[:, :3], np.zeros(len(bone), 'u1')], np.c_[wt[:, :3], np.zeros(len(wt), 'u1')]); parts = []
        for k in np.unique(code):
            kind, piece = int(k) % 16, int(k) // 16; label, rough = self.KIND.get(kind, ('clothes', .9)); tint = (1, 1, 1)
            if piece and head.get('tints', {}).get(str(piece)):
                # Dyed as src/people.js does: the cloth was painted grey, .6445 of white.
                c = linear([(head['tints'][str(piece)][0] >> s & 255) / 255 for s in (16, 8, 0)]); c = c + (c @ [.2126, .7152, .0722] - c) * .38; tint = np.clip(c / .6445, 0, 1); label += f', piece {piece}'
            m = g.material(label, tint, rough, 0., .42 if kind == 2 else None, maps={'baseColorTexture': base, 'occlusionTexture': open_})
            parts.append((m, tri[code == k], {'POSITION': p, 'NORMAL': nrm, 'TEXCOORD_0': u.astype('f4'), 'JOINTS_0': joints, 'WEIGHTS_0': share}))
        at = {k: j['at'] for k, j in head['joints'].items() if 'at' in j}; at['lids'] = at['lidsLow'] = list((np.array(at['eyeL']) + at['eyeR']) / 2)
        root = g.node(extras['name']); skeleton(g, root, at, self.PARENT, head['bones']); g.node('body', root, mesh=g.mesh('body', parts), skin=0); g.save(out); return len(tri)
