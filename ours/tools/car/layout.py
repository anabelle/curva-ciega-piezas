# Top-down density map of triangle centres (x across, z down), to see how a file is laid out.
# uv run --with numpy python tools/car/layout.py in.glb
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from inspect_glb import load, primitives
j, b = load(sys.argv[1])
cs = [pw[idx.reshape(-1, 3)].mean(1) for _, _, pw, _, idx in primitives(j, b)]
c = np.concatenate(cs)
lo, hi = c.min(0), c.max(0)
print('x', lo[0].round(2), hi[0].round(2), 'y', lo[1].round(2), hi[1].round(2), 'z', lo[2].round(2), hi[2].round(2))
H, _, _ = np.histogram2d(c[:, 2], c[:, 0], bins=(24, 48))
chars = ' .:-=+*#%@'
for row in H:
    print(''.join(chars[min(9, int(np.log1p(v) / np.log1p(H.max()) * 9.99))] for v in row))
