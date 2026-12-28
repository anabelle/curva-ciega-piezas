# Print a glTF binary's nodes, meshes, materials and overall size.
# uv run tools/car/inspect_glb.py model.glb
import json, struct, sys
import numpy as np

def load(path):
    b = open(path, 'rb').read()
    assert b[:4] == b'glTF'
    n = struct.unpack_from('<I', b, 12)[0]
    j = json.loads(b[20:20 + n])
    bin_ = b[20 + n + 8:]
    return j, bin_

COMP = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def accessor(j, bin_, i):
    a = j['accessors'][i]
    v = j['bufferViews'][a['bufferView']]
    k = SIZE[a['type']]
    dt = np.dtype(COMP[a['componentType']])
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = v.get('byteStride', 0) or dt.itemsize * k
    raw = np.frombuffer(bin_, dtype=np.uint8, count=stride * (a['count'] - 1) + dt.itemsize * k, offset=off)
    out = np.lib.stride_tricks.as_strided(raw, shape=(a['count'], dt.itemsize * k), strides=(stride, 1)).copy()
    arr = out.view(dt).reshape(a['count'], k)
    if a.get('normalized'):
        arr = arr.astype(np.float32) / np.iinfo(dt).max
    return arr

def quat_mat(q):
    x, y, z, w = q
    return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)],
                     [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)],
                     [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])

def local(n):
    if 'matrix' in n:
        return np.array(n['matrix'], dtype=np.float64).reshape(4, 4).T
    m = np.eye(4)
    s = np.array(n.get('scale', [1, 1, 1]))
    m[:3, :3] = quat_mat(n.get('rotation', [0, 0, 0, 1])) * s
    m[:3, 3] = n.get('translation', [0, 0, 0])
    return m

def walk(j):
    """Yield (node_index, node, world_matrix, path) for every node."""
    scene = j['scenes'][j.get('scene', 0)]
    stack = [(i, np.eye(4), '') for i in scene['nodes']]
    while stack:
        i, parent, path = stack.pop()
        n = j['nodes'][i]
        m = parent @ local(n)
        p = path + '/' + n.get('name', str(i))
        yield i, n, m, p
        for c in n.get('children', []):
            stack.append((c, m, p))

def primitives(j, bin_):
    """Yield (path, material_name, positions_world, normals_world, indices)."""
    for i, n, m, p in walk(j):
        if 'mesh' not in n:
            continue
        for prim in j['meshes'][n['mesh']]['primitives']:
            pos = accessor(j, bin_, prim['attributes']['POSITION']).astype(np.float64)
            pw = pos @ m[:3, :3].T + m[:3, 3]
            nrm = prim['attributes'].get('NORMAL')
            nw = None
            if nrm is not None:
                nm = np.linalg.inv(m[:3, :3]).T
                nw = accessor(j, bin_, nrm).astype(np.float64) @ nm.T
                nw /= np.linalg.norm(nw, axis=1, keepdims=True) + 1e-12
            idx = accessor(j, bin_, prim['indices']).ravel() if 'indices' in prim else np.arange(len(pos))
            mode = prim.get('mode', 4)
            if mode == 5:    # triangle strip: alternate winding
                k = np.arange(len(idx) - 2)
                idx = np.stack([idx[k], idx[k + 1 + (k & 1)], idx[k + 2 - (k & 1)]], 1).ravel()
            elif mode == 6:  # triangle fan
                k = np.arange(1, len(idx) - 1)
                idx = np.stack([np.full(len(k), idx[0]), idx[k], idx[k + 1]], 1).ravel()
            elif mode != 4:  # points / lines: no surface
                continue
            mat = j['materials'][prim['material']] if 'material' in prim else {'name': 'none'}
            yield p, mat, pw, nw, idx

if __name__ == '__main__':
    j, bin_ = load(sys.argv[1])
    lo, hi, tris = np.full(3, 1e9), np.full(3, -1e9), 0
    mats = {}
    for p, mat, pw, nw, idx in primitives(j, bin_):
        lo, hi = np.minimum(lo, pw.min(0)), np.maximum(hi, pw.max(0))
        t = len(idx) // 3
        tris += t
        pb = mat.get('pbrMetallicRoughness', {})
        key = mat.get('name', '?')
        e = mats.setdefault(key, [0, pb.get('baseColorFactor'), 'tex' if 'baseColorTexture' in pb else '', pb.get('metallicFactor'), pb.get('roughnessFactor'), set()])
        e[0] += t
        e[5].add(p.split('/')[-1][:28])
    print('bounds', lo.round(3), hi.round(3), 'size', (hi - lo).round(3), 'tris', tris)
    for k, (t, c, tex, met, rough, nodes) in sorted(mats.items(), key=lambda x: -x[1][0]):
        print(f'{t:7d} {k[:30]:30s} col={np.round(c,2).tolist() if c else None} {tex} met={met} r={rough} nodes={sorted(nodes)[:6]}')
