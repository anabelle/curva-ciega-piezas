# Material table: name, triangles, base colour, metal/rough, alpha, texture, centre.
# uv run --with numpy python tools/car/materials.py in.glb [x_lo x_hi]
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from inspect_glb import load, primitives
j, b = load(sys.argv[1])
xr = tuple(map(float, sys.argv[2:4])) if len(sys.argv) > 3 else None
acc = {}
for path, mat, pw, nw, idx in primitives(j, b):
    v = pw[idx.reshape(-1, 3)].mean(1)
    if xr: v = v[(v[:, 0] > xr[0]) & (v[:, 0] < xr[1])]
    if not len(v): continue
    n = mat.get('name', 'none')
    a = acc.setdefault(n, [mat, []]); a[1].append(v)
for n, (mat, vs) in sorted(acc.items(), key=lambda x: -sum(len(v) for v in x[1][1])):
    v = np.concatenate(vs); pbr = mat.get('pbrMetallicRoughness', {})
    c = pbr.get('baseColorFactor', [1, 1, 1, 1])
    print(f"{n[:24]:24s} {len(v):6d} rgb {np.round(c[:3],2)} a {c[3]:.2f} m {pbr.get('metallicFactor',1):.1f} r {pbr.get('roughnessFactor',1):.1f} "
          f"{mat.get('alphaMode','OPAQUE')[:5]} tex {'Y' if 'baseColorTexture' in pbr else '-'} centre {v.mean(0).round(2)} size {(v.max(0)-v.min(0)).round(2)}")
