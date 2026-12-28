"""Writes a GLB (glTF 2.0, binary) from numpy arrays, with nothing but numpy. Metres, y up, the front looking at +z."""
import json, struct
import numpy as np

KIND = {np.dtype('f4'): 5126, np.dtype('u4'): 5125, np.dtype('u2'): 5123, np.dtype('u1'): 5121}
SHAPE = {1: 'SCALAR', 2: 'VEC2', 3: 'VEC3', 4: 'VEC4', 16: 'MAT4'}

class Glb:
    def __init__(self, credit, extras=None):
        self.j = {'asset': {'version': '2.0', 'generator': 'tools/share', 'copyright': credit}, 'scene': 0, 'scenes': [{'nodes': []}], 'nodes': [], 'meshes': [],
                  'accessors': [], 'bufferViews': [], 'buffers': [{}], 'materials': []}
        if extras: self.j['asset']['extras'] = extras
        self.b = bytearray()

    def view(self, data, target=None):
        self.b += b'\0' * (-len(self.b) % 4)
        v = {'buffer': 0, 'byteOffset': len(self.b), 'byteLength': len(data)}
        if target: v['target'] = target
        self.b += data; self.j['bufferViews'].append(v); return len(self.j['bufferViews']) - 1

    def array(self, a, target=None, bounds=False, unit=False):
        a = np.ascontiguousarray(a); w = a.shape[1] if a.ndim > 1 else 1
        c = {'bufferView': self.view(a.tobytes(), target), 'componentType': KIND[a.dtype], 'count': len(a), 'type': SHAPE[w]}
        if unit: c['normalized'] = True
        if bounds: c['min'], c['max'] = [[float(v) for v in f(0)] for f in (a.min, a.max)]
        self.j['accessors'].append(c); return len(self.j['accessors']) - 1

    def material(self, name, colour, rough=.8, metal=0., alpha=None, both=True, glow=None, maps=None, **more):
        """colour: linear, as glTF wants it. maps: {baseColorTexture|metallicRoughnessTexture|...: texture}."""
        m = {'name': name, 'pbrMetallicRoughness': {'baseColorFactor': [round(float(c), 4) for c in colour][:3] + [1.], 'metallicFactor': metal, 'roughnessFactor': rough}}
        if both: m['doubleSided'] = True
        if glow: m['emissiveFactor'] = glow
        if alpha: m.update(alphaMode='MASK', alphaCutoff=alpha)
        for k, t in (maps or {}).items(): (m['pbrMetallicRoughness'] if k in ('baseColorTexture', 'metallicRoughnessTexture') else m)[k] = {'index': t}
        m.update(more); self.j['materials'].append(m); return len(self.j['materials']) - 1

    def texture(self, data, mime, repeat=False):
        self.j.setdefault('samplers', [{'wrapS': 33071, 'wrapT': 33071, 'magFilter': 9729, 'minFilter': 9987}, {'magFilter': 9729, 'minFilter': 9987}])
        self.j.setdefault('images', []).append({'bufferView': self.view(data), 'mimeType': mime})
        self.j.setdefault('textures', []).append({'source': len(self.j['images']) - 1, 'sampler': int(repeat)}); return len(self.j['textures']) - 1

    def mesh(self, name, parts):
        """parts: [(material, triangles, {POSITION:, NORMAL:, COLOR_0: (u1, linear), TEXCOORD_0:, JOINTS_0:, WEIGHTS_0:})]. Only the points each part uses are kept."""
        out = []
        for material, tri, attrs in parts:
            # Which side is the front is read from the order of the corners: they are put in the order that agrees with the normals.
            tri = np.array(tri); p, n = attrs['POSITION'], attrs['NORMAL']; wrong = np.einsum('ij,ij->i', np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]), n[tri].sum(1)) < 0
            tri[wrong] = tri[wrong][:, [0, 2, 1]]
            used, tri = np.unique(tri.ravel(), return_inverse=True); at = {}
            for k, a in attrs.items():
                a = a[used]
                if k == 'COLOR_0' and a.shape[1] == 3: a = np.c_[a, np.full(len(a), np.iinfo(a.dtype).max, a.dtype)]
                at[k] = self.array(a, 34962, k == 'POSITION', k in ('COLOR_0',) or (k == 'WEIGHTS_0' and a.dtype != np.dtype('f4')))
            out.append({'attributes': at, 'indices': self.array(tri.ravel().astype('u2' if len(used) < 65535 else 'u4'), 34963), 'material': material})
        self.j['meshes'].append({'name': name, 'primitives': out}); return len(self.j['meshes']) - 1

    def node(self, name, parent=None, **more):
        self.j['nodes'].append({'name': name, **more}); i = len(self.j['nodes']) - 1
        if parent is None: self.j['scenes'][0]['nodes'].append(i)
        else: self.j['nodes'][parent].setdefault('children', []).append(i)
        return i

    def save(self, path):
        self.b += b'\0' * (-len(self.b) % 4); self.j['buffers'][0]['byteLength'] = len(self.b)
        text = json.dumps({k: v for k, v in self.j.items() if v != []}, ensure_ascii=False, separators=(',', ':')).encode(); text += b' ' * (-len(text) % 4)
        with open(path, 'wb') as f:
            f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(text) + len(self.b)))
            f.write(struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(self.b), b'BIN\0')); f.write(self.b)

def normals(p, tri):
    """Smooth ones, from the triangles."""
    n = np.zeros(p.shape); f = np.cross(p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]])
    for k in range(3): np.add.at(n, tri[:, k], f)
    return unit(n).astype('f4')

def unit(n):
    l = np.linalg.norm(n, axis=1, keepdims=True); return np.where(l > 1e-9, n / np.maximum(l, 1e-9), [0, 1, 0])

def linear(c):
    c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
