# /// script
# dependencies = ["numpy"]
# ///
"""Print a per-km profile and the tightest bends of src/routes/choachi-line.js."""
import base64, json, re
from pathlib import Path
import numpy as np

t = (Path(__file__).resolve().parents[2] / 'src/routes/choachi-line.js').read_text()
meta = json.loads(re.search(r'meta=(\{.*\})', t).group(1))
a = np.frombuffer(base64.b64decode(re.search(r"xzy='([^']+)'", t).group(1)), '<f4').reshape(-1, 3)
step = meta['step']; x, z, y = a.T
seg = np.hypot(np.diff(x), np.diff(z)); print('segment min/max', seg.min(), seg.max())
g = np.diff(y) / step
for km in range(0, 40):
    s = slice(int(km * 1000 / step), int((km + 1) * 1000 / step))
    if s.start >= len(y) - 1:
        break
    print(km, 'alt %.0f' % (y[s.start] + meta['altitudeBase']), 'max %.1f%%' % (np.abs(g[s]).max() * 100), 'mean %.1f%%' % (g[s].mean() * 100))
h = np.unwrap(np.arctan2(np.diff(x), -np.diff(z))); k = np.abs(np.diff(h)) / step
idx = np.argsort(-k)[:10]
print('tightest (d m, radius m):', [(int(i * step), round(1 / k[i], 1)) for i in sorted(idx)])
