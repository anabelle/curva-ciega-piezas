# Connected components of a glb's meshes: size, bounds, triangle count.
# uv run --with numpy --with scipy python tools/car/components.py model.glb [node-substring]
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from inspect_glb import load, primitives

j, b = load(sys.argv[1])
want = sys.argv[2] if len(sys.argv) > 2 else ''
for path, mat, pw, nw, idx in primitives(j, b):
    if want not in path:
        continue
    # Weld positions so seams don't split components.
    key = np.round(pw / 1e-4).astype(np.int64)
    _, weld = np.unique(key, axis=0, return_inverse=True)
    weld = weld.ravel()
    t = weld[idx.reshape(-1, 3)]
    n = weld.max() + 1
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]]])
    g = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n))
    k, lab = connected_components(g, directed=False)
    tri_lab = lab[t[:, 0]]
    P = np.zeros((n, 3)); P[weld] = pw
    print(path, 'tris', len(t), 'components', k, 'bounds', pw.min(0).round(3), pw.max(0).round(3))
    counts = np.bincount(tri_lab, minlength=k)
    for c in np.argsort(-counts)[:25]:
        v = np.unique(t[tri_lab == c])
        lo, hi = P[v].min(0), P[v].max(0)
        print(f'  comp {c:4d} tris {counts[c]:6d} centre {((lo+hi)/2).round(3)} size {(hi-lo).round(3)}')
