# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""What the city's lidar says of the height of the road to Choachí, as far as it reaches: tools/share/lidar-heights.json.

The heights of the game are Copernicus's (30 m, trees and roofs counted as ground). Bogotá gives away a bare-earth model of 2025:
«Modelo Digital de Terreno de la ciudad de Bogotá. Año 2025», Secretaría Distrital de Planeación, IDECA - UAECD, CC BY 4.0.
Every 10 m: the middle height of the asphalt, 0 and 2 m to each side.   uv run tools/share/lidar_heights.py"""
import base64, json, math, re, urllib.parse, urllib.request
from pathlib import Path
import numpy as np, tifffile, io
from scipy.ndimage import map_coordinates
ROOT = Path(__file__).resolve().parents[2]; KEEP = ROOT/'temp/lidar'; KEEP.mkdir(parents=True, exist_ok=True)
URL = 'https://serviciosgis.catastrobogota.gov.co/image/rest/services/Imagenes/modelodigitalterreno2025funcion/ImageServer/exportImage?'
text = (ROOT/'src/routes/choachi-line.js').read_text()
p = np.frombuffer(base64.b64decode(re.search(r"xzy='([^']+)'", text)[1]), '<f4').reshape(-1, 3).astype(float)
MX, MY, E0, N0 = math.cos(math.radians(4.57))*111320., 110574., -7254.85858936, 2991.7198265
CELL, TILE = 2, 2000
tiles = {}
def tile(i, j):
    if (i, j) not in tiles:
        f = KEEP/f'{i}_{j}.tif'
        if not f.exists():
            lo = [-74+(E0+(i+k)*TILE)/MX for k in (0, 1)]; la = [4.57+(N0-(j+k)*TILE)/MY for k in (1, 0)]
            q = dict(f='image', bbox=f'{lo[0]:.9f},{la[0]:.9f},{lo[1]:.9f},{la[1]:.9f}', bboxSR=4326, imageSR=4326, size=f'{TILE//CELL},{TILE//CELL}',
                     interpolation='RSP_BilinearInterpolation', format='tiff', pixelType='F32')
            f.write_bytes(urllib.request.urlopen(urllib.request.Request(URL+urllib.parse.urlencode(q), headers={'User-Agent': 'road-heights/1.0'}), timeout=170).read())
        a = tifffile.imread(io.BytesIO(f.read_bytes())).astype(float); tiles[i, j] = np.where((a < 1500) | (a > 4500), np.nan, a)
    return tiles[i, j]
def height(x, z):
    i, j = int(x//TILE), int(z//TILE)
    return map_coordinates(tile(i, j), [[(z-j*TILE)/CELL-.5], [(x-i*TILE)/CELL-.5]], order=1, mode='nearest')[0]
rows = []
for k in range(0, len(p), 5):
    t = p[min(k+1, len(p)-1)]-p[max(k-1, 0)]; t = t[:2]/np.hypot(*t[:2])
    h = [height(p[k, 0]-t[1]*o, p[k, 1]+t[0]*o) for o in (-2, 0, 2)]
    if np.isfinite(h).all(): rows.append([k*2, round(float(np.median(h)), 2)])
(ROOT/'tools/share/lidar-heights.json').write_text('{"step":10,"rows":[\n'+',\n'.join(json.dumps(r) for r in rows)+'\n]}\n')
r = np.array(rows); d = p[(r[:, 0]//2).astype(int), 2]+1800-r[:, 1]
print(len(rows), 'heights, from', r[0, 0], 'to', r[-1, 0])
for a in np.arange(0, r[-1, 0]+1, 1000):
    m = (r[:, 0] >= a) & (r[:, 0] < a+1000)
    if m.any(): print(f'km {a/1000:.0f}: {m.sum():3d}  road minus lidar: {d[m].min():6.1f} .. {np.median(d[m]):5.1f} .. {d[m].max():5.1f}')
m = r[:, 0] <= 1600; print('first 1.6 km', d[m].min().round(1), d[m].max().round(1), 'at 0:', d[0].round(2))
