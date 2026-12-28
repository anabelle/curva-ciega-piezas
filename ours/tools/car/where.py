# Where each material sits (after the same orientation the converter uses: not applied).
# uv run --with numpy python tools/car/where.py in.glb [names...]
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from inspect_glb import load, primitives
j, b = load(sys.argv[1])
want = set(sys.argv[2:])
acc = {}
for path, mat, pw, nw, idx in primitives(j, b):
    n = mat.get('name', 'none')
    if want and n not in want: continue
    v = pw[idx]
    lo, hi = acc.get(n, (v.min(0), v.max(0)))
    acc[n] = (np.minimum(lo, v.min(0)), np.maximum(hi, v.max(0)))
for n, (lo, hi) in sorted(acc.items(), key=lambda x: x[1][0][2]):
    print(f'{n[:22]:22s} centre {((lo+hi)/2).round(3)} size {(hi-lo).round(3)}')
