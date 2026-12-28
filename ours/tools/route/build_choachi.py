# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "scipy", "tifffile", "imagecodecs"]
# ///
"""Build the Bogotá – Choachí route from OpenStreetMap + Copernicus GLO-30.

Outputs
  src/routes/choachi-line.js   centerline (x east, z = -north, y altitude) every STEP m, base64 Float32
  data-cache/choachi-ground.f32 + .json   road-corrected heightfield raster for tools/route/corridor.mjs

Run: uv run tools/route/build_choachi.py   (downloads are cached in data-cache/)
Data: © OpenStreetMap contributors (ODbL); Copernicus DEM GLO-30 © DLR e.V. 2010-2014 and
© Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the EU and ESA.
"""
import base64, json, math, os, sys, time, urllib.request
from pathlib import Path
import numpy as np
from scipy import ndimage
import tifffile

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / 'data-cache'; CACHE.mkdir(exist_ok=True)
OUT = ROOT / 'src' / 'routes'; OUT.mkdir(parents=True, exist_ok=True)
UA = {'User-Agent': 'iguazo-racing-route-builder/0.1 (private game prototype)'}
NAME = 'Vía Bogotá - Choachí'
SEED = (-73.95, 4.53, -73.93, 4.56)  # a rural tile the road crosses
STEP = 2.0          # output spacing along the road (m)
CELL = 5.0          # heightfield raster cell (m)
MARGIN = 700.0      # raster margin around the road (m)
LAT0, LON0 = 4.57, -74.0  # local tangent plane origin
R_MIN = 12.0        # tightest drivable bend radius (m)
MAX_GRADE = 0.15    # steepest drivable grade
START_TRIM = 60      # metres skipped at the Bogotá junction
FAR = 7000.0        # distant terrain reach around the road (m)
FAR_CELL = 75.0     # distant terrain cell (m)
HOR = 55000.0       # horizon terrain reach (m): Bogotá savanna, Chingaza, Sumapaz
HOR_CELL = 300.0    # horizon cell (m), block-averaged from 30 m


def fetch(url, path):
    if path.exists() and path.stat().st_size > 0:
        return path.read_bytes()
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                data = r.read()
            path.write_bytes(data)
            return data
        except Exception as e:  # noqa: BLE001
            print('retry', url, e, file=sys.stderr); time.sleep(3 + attempt * 5)
    raise SystemExit('download failed: ' + url)


def worldcover():
    """ESA WorldCover 10 m land cover (CC BY 4.0) → nearest-class sampler(lat, lon)."""
    name = 'ESA_WorldCover_10m_2021_v200_N03W075_Map'  # 3°×3° tile: 3–6 N, 75–72 W
    path = CACHE / (name + '.tif')
    fetch(f'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/{name}.tif', path)
    full = tifffile.imread(path)
    lat1, lat0, lon0, lon1 = 5.2, 3.95, -74.6, -73.35  # crop to the horizon window
    h, w = full.shape  # pixel-is-area, row 0 = 6 N
    r0, r1 = int((6 - lat1) * h / 3), int((6 - lat0) * h / 3)
    c0, c1 = int((lon0 + 75) * w / 3), int((lon1 + 75) * w / 3)
    crop = np.array(full[r0:r1, c0:c1]); del full

    def sample(lat, lon):
        r = np.clip(((6 - lat) * h / 3 - r0).astype(int), 0, crop.shape[0] - 1)
        c = np.clip(((lon + 75) * w / 3 - c0).astype(int), 0, crop.shape[1] - 1)
        return crop[r, c]
    return sample


def api(path, key):
    return json.loads(fetch('https://api.openstreetmap.org/api/0.6/' + path, CACHE / key))


def osm_road():
    """Walk the named road from a seed tile outward via node -> ways lookups."""
    nodes, ways = {}, {}
    seed = api('map.json?bbox=%.3f,%.3f,%.3f,%.3f' % SEED, 'osm-seed.json')['elements']
    queue = [e['id'] for e in seed if e['type'] == 'way' and e.get('tags', {}).get('name') == NAME]
    seen_nodes = set()
    while queue:
        wid = queue.pop()
        if wid in ways:
            continue
        for e in api(f'way/{wid}/full.json', f'osm-way-{wid}.json')['elements']:
            if e['type'] == 'node':
                nodes[e['id']] = (e['lat'], e['lon'])
            elif e['type'] == 'way':
                ways[wid] = e['nodes']
        for nid in (ways[wid][0], ways[wid][-1]):
            if nid in seen_nodes:
                continue
            seen_nodes.add(nid)
            for e in api(f'node/{nid}/ways.json', f'osm-node-{nid}-ways.json')['elements']:
                if e.get('tags', {}).get('name') == NAME and e['id'] not in ways:
                    queue.append(e['id'])
    # Chain ways that share endpoints into the longest path.
    ends = {}
    for wid, ns in ways.items():
        ends.setdefault(ns[0], []).append(wid); ends.setdefault(ns[-1], []).append(wid)
    tips = [n for n, w in ends.items() if len(w) == 1]
    best = []
    for tip in tips:
        path, used, cur = [tip], set(), tip
        while True:
            nxt = [w for w in ends.get(cur, []) if w not in used]
            if not nxt:
                break
            w = nxt[0]; used.add(w)
            ns = ways[w] if ways[w][0] == cur else ways[w][::-1]
            path += ns[1:]; cur = ns[-1]
        if len(path) > len(best):
            best = path
    pts = [nodes[n] for n in best if n in nodes]
    if pts[0][1] > pts[-1][1]:  # start on the Bogotá (west) end
        pts = pts[::-1]
    print(f'OSM: {len(ways)} ways, {len(tips)} tips, chain {len(pts)} nodes', file=sys.stderr)
    return np.array(pts)


def to_local(lat, lon):
    e = (lon - LON0) * math.cos(math.radians(LAT0)) * 111320.0
    n = (lat - LAT0) * 110574.0
    return e, n


def resample(xy, step):
    seg = np.hypot(*np.diff(xy, axis=0).T)
    s = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(0, s[-1], step)
    return np.stack([np.interp(t, s, xy[:, 0]), np.interp(t, s, xy[:, 1])], 1)


def dem_tiles():
    tiles = []
    for lat, lon in ((4, -75), (4, -74), (5, -75), (5, -74), (3, -75), (3, -74)):
        name = f'Copernicus_DSM_COG_10_N{lat:02d}_00_W{-lon:03d}_00_DEM'
        path = CACHE / (name + '.tif')
        fetch(f'https://copernicus-dem-30m.s3.amazonaws.com/{name}/{name}.tif', path)
        a = tifffile.imread(path).astype(np.float32)
        tiles.append((lat, lon, a))
    return tiles


def dem_sampler(tiles):
    def sample(lat, lon):
        out = np.full(lat.shape, np.nan, np.float32)
        for tl, tn, a in tiles:
            h, w = a.shape  # pixel-is-point grid, row 0 = north edge (lat+1)
            m = (lat >= tl) & (lat <= tl + 1) & (lon >= tn) & (lon <= tn + 1)
            r = (tl + 1 - lat[m]) * (h - 1) if h > 1 else 0
            c = (lon[m] - tn) * (w - 1)
            out[m] = ndimage.map_coordinates(a, [r, c], order=1, mode='nearest')
        return out
    return sample


def gauss(v, sigma_samples):
    return ndimage.gaussian_filter1d(v, sigma_samples, mode='nearest')


def road_line():
    """OSM road → smoothed 1 m polyline in the local plane (east, north). Returns (ll, line)."""
    ll = osm_road()
    e, n = to_local(ll[:, 0], ll[:, 1])
    raw = np.stack([e, n], 1)
    line = resample(raw, 1.0)[START_TRIM:]  # drop the junction stub at the Bogotá end
    # Smooth the polyline corners; sigma 7 m keeps hairpins but removes node kinks.
    line = np.stack([gauss(line[:, 0], 7), gauss(line[:, 1], 7)], 1)
    line = resample(line, 1.0)
    # Open any bend tighter than R_MIN with extra local smoothing (OSM kinks, junction stubs).
    for _ in range(60):
        hd = np.unwrap(np.arctan2(np.gradient(line[:, 0]), np.gradient(line[:, 1])))
        r = 1 / np.maximum(np.abs(np.gradient(gauss(hd, 2))), 1e-6)
        tight = ndimage.binary_dilation(r < R_MIN, iterations=25)
        if not tight.any():
            break
        w = gauss(tight.astype(float), 6)[:, None]
        soft = np.stack([gauss(line[:, 0], 5), gauss(line[:, 1], 5)], 1)
        line = resample(line * (1 - w) + soft * w, 1.0)
    return ll, line


def main():
    ll, line = road_line()
    head = np.unwrap(np.arctan2(np.gradient(line[:, 0]), np.gradient(line[:, 1])))
    kappa = np.gradient(gauss(head, 3))
    radius = 1 / np.maximum(np.abs(kappa), 1e-6)
    tiles = dem_tiles(); sample = dem_sampler(tiles)
    lat = LAT0 + line[:, 1] / 110574.0
    lon = LON0 + line[:, 0] / (math.cos(math.radians(LAT0)) * 111320.0)
    alt_raw = sample(lat, lon)
    # DSM includes canopy, buildings and valley walls; build a drivable profile:
    # low-pass, then limit the grade and pull the long-scale shape back to the data.
    alt = gauss(alt_raw, 60)
    target = alt.copy()
    for _ in range(12):
        alt = alt + gauss(target - alt, 350)
        g = np.clip(np.gradient(alt), -MAX_GRADE, MAX_GRADE)
        alt = np.cumsum(g) - g[0] + alt[0]
    alt = gauss(alt, 8)
    grade = np.gradient(alt)
    L = len(line)
    print(f'length {L/1000:.2f} km; alt start {alt[0]:.0f} max {alt.max():.0f} at {alt.argmax()/1000:.1f} km end {alt[-1]:.0f} min {alt.min():.0f}', file=sys.stderr)
    print(f'grade p50 {np.percentile(np.abs(grade),50)*100:.1f}% p95 {np.percentile(np.abs(grade),95)*100:.1f}% max {np.abs(grade).max()*100:.1f}%', file=sys.stderr)
    print(f'radius <15m: {(radius<15).sum()} m, <30m: {(radius<30).sum()} m, min {radius.min():.1f} m', file=sys.stderr)

    # Keep world heights positive: Strada has sea-level water and haze planes near y=0.
    Y0 = float(math.floor(alt.min() / 100) * 100 - 100)
    idx = np.arange(0, L, int(STEP))
    xs, zs, ys = line[idx, 0] - line[0, 0], -(line[idx, 1] - line[0, 1]), alt[idx] - Y0
    buf = np.stack([xs, zs, ys], 1).astype('<f4').tobytes()
    km = lambda d: round(d)  # noqa: E731
    meta = {'name': 'Bogotá – Choachí', 'step': STEP, 'count': len(idx), 'length': float(idx[-1]),
            'altitudeBase': Y0, 'origin': {'lat': float(ll[0, 0]), 'lon': float(ll[0, 1])}}
    (OUT / 'choachi-line.js').write_text(
        '// Generated by tools/route/build_choachi.py — do not edit.\n'
        '// Road geometry derived from © OpenStreetMap contributors (ODbL 1.0) and Copernicus DEM GLO-30.\n'
        f'export const meta={json.dumps(meta, ensure_ascii=False)}\n'
        f'export const xzy=\'{base64.b64encode(buf).decode()}\'\n')

    # Road-corrected heightfield in world coordinates (x east, z south), cell CELL.
    wx, wz = line[:, 0] - line[0, 0], -(line[:, 1] - line[0, 1])
    x0, x1 = wx.min() - MARGIN, wx.max() + MARGIN
    z0, z1 = wz.min() - MARGIN, wz.max() + MARGIN
    nx, nz = int((x1 - x0) / CELL) + 1, int((z1 - z0) / CELL) + 1
    gx = x0 + np.arange(nx) * CELL; gz = z0 + np.arange(nz) * CELL
    GX, GZ = np.meshgrid(gx, gz)
    glat = LAT0 + (-(GZ) + line[0, 1]) / 110574.0
    glon = LON0 + (GX + line[0, 0]) / (math.cos(math.radians(LAT0)) * 111320.0)
    dem = sample(glat.ravel(), glon.ravel()).reshape(GX.shape) - Y0
    dem = ndimage.gaussian_filter(dem, 1.2)  # soften 30 m DSM steps (5 m cells)
    seed = np.ones(GX.shape, bool); roady = np.zeros(GX.shape, np.float32)
    ci = np.clip(((wx - x0) / CELL).round().astype(int), 0, nx - 1)
    ri = np.clip(((wz - z0) / CELL).round().astype(int), 0, nz - 1)
    seed[ri, ci] = False; roady[ri, ci] = alt - Y0
    dist, (ir, ic) = ndimage.distance_transform_edt(seed, sampling=CELL, return_indices=True)
    base = roady[ir, ic]
    reach = np.maximum(0, dist - 7.0)
    # Cut slopes above the road (steep), fill slopes below (gentler).
    ground = base + np.clip(dem - base, -0.9 * reach, 1.35 * reach)
    ground = ground.astype('<f4')
    (CACHE / 'choachi-ground.f32').write_bytes(ground.tobytes())
    (CACHE / 'choachi-ground.json').write_text(json.dumps({'x0': x0, 'z0': z0, 'cell': CELL, 'nx': nx, 'nz': nz}))
    print(f'raster {nx}x{nz} cells, dem range {np.nanmin(dem):.0f}..{np.nanmax(dem):.0f} m rel', file=sys.stderr)

    # Distant terrain: coarse DEM out to FAR m around the road.
    fx0, fx1 = wx.min() - FAR, wx.max() + FAR
    fz0, fz1 = wz.min() - FAR, wz.max() + FAR
    fnx, fnz = int((fx1 - fx0) / FAR_CELL) + 1, int((fz1 - fz0) / FAR_CELL) + 1
    FX, FZ = np.meshgrid(fx0 + np.arange(fnx) * FAR_CELL, fz0 + np.arange(fnz) * FAR_CELL)
    flat = LAT0 + (-(FZ) + line[0, 1]) / 110574.0
    flon = LON0 + (FX + line[0, 0]) / (math.cos(math.radians(LAT0)) * 111320.0)
    fdem = sample(flat.ravel(), flon.ravel()).reshape(FX.shape) - Y0
    fdem = np.where(np.isnan(fdem), np.nanmin(fdem), fdem)
    # True heights: beside the road the middle land takes its place (tools/route/mid.mjs, run after corridor.mjs).
    raw = np.clip(np.round(fdem * 10), -32768, 32767).astype('<i2')
    fmeta = {'x0': float(fx0), 'z0': float(fz0), 'cell': FAR_CELL, 'nx': fnx, 'nz': fnz}
    (OUT / 'choachi-far.js').write_text(
        '// Generated by tools/route/build_choachi.py — do not edit.\n'
        '// Distant terrain from Copernicus DEM GLO-30 (© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH\n'
        '// 2014-2018, provided under COPERNICUS by the European Union and ESA). Heights in decimetres, row-major z then x.\n'
        f'export const far={{...{json.dumps(fmeta)},data:\'{base64.b64encode(raw.tobytes()).decode()}\'}}\n')
    print(f'far grid {fnx}x{fnz} @ {FAR_CELL} m, {raw.nbytes/1024:.0f} KiB', file=sys.stderr)

    # Horizon: block means of 30 m DEM samples on a 300 m grid, and the share of each
    # land-cover class per cell from ESA WorldCover (tree, open, crop, built, water).
    wc = worldcover()
    # Tree cover beside the road (WorldCover class 10), every 10 m of road, per side
    # (+l = right of travel), near band 10-60 m and far band 60-250 m. Scenery uses it
    # so the woods and the open páramo/pasture views fall where they really are.
    tan = np.gradient(line, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True)
    right = np.stack([tan[:, 1], -tan[:, 0]], 1)  # east/north right-hand normal
    bins = np.arange(0, L, 10)
    bands = {'near': (12, 22, 34, 46, 58), 'far': (75, 110, 150, 195, 240)}
    prof = np.zeros((len(bins), 4), np.float32)
    for col, (side, band) in enumerate((s, b) for s in (1, -1) for b in ('near', 'far')):
        acc = np.zeros(len(bins), np.float32)
        for off in (-4, 0, 4):
            k = np.clip(bins + off, 0, L - 1)
            for l in bands[band]:
                p = line[k] + right[k] * side * l
                la = LAT0 + p[:, 1] / 110574.0
                lo = LON0 + p[:, 0] / (math.cos(math.radians(LAT0)) * 111320.0)
                acc += wc(la, lo) == 10
        prof[:, col] = acc / (3 * len(bands[band]))
    cov = np.round(prof * 255).astype(np.uint8)
    (OUT / 'choachi-cover.js').write_text(
        '// Generated by tools/route/build_choachi.py — do not edit.\n'
        '// Tree cover beside the road from ESA WorldCover 2021 (© ESA WorldCover project / Contains modified\n'
        '// Copernicus Sentinel data (2021) processed by ESA WorldCover consortium, CC BY 4.0).\n'
        '// Every 10 m: right near (10-60 m), right far (60-250 m), left near, left far; 0-255.\n'
        f'export const cover={{step:10,data:\'{base64.b64encode(cov.tobytes()).decode()}\'}}\n')
    print(f'roadside tree cover: near {prof[:, [0, 2]].mean()*100:.0f}% far {prof[:, [1, 3]].mean()*100:.0f}%; '
          + ' '.join(f'{i}km:{prof[i*100, [0, 2]].mean()*100:.0f}' for i in range(0, L // 1000, 3)), file=sys.stderr)

    cx, cz = (wx.min() + wx.max()) / 2, (wz.min() + wz.max()) / 2
    sub = 10
    hn = int(2 * HOR / HOR_CELL) + 1
    hx0, hz0 = cx - HOR, cz - HOR
    fine = hx0 - HOR_CELL / 2 + (np.arange(hn * sub) + .5) * HOR_CELL / sub
    finez = hz0 - HOR_CELL / 2 + (np.arange(hn * sub) + .5) * HOR_CELL / sub
    hdem = np.empty((hn * sub, hn * sub), np.float32)
    cover = np.empty((hn * sub, hn * sub), np.uint8)
    for r0 in range(0, hn * sub, 500):  # strips to bound memory
        GX, GZ = np.meshgrid(fine, finez[r0:r0 + 500])
        hl = LAT0 + (-(GZ) + line[0, 1]) / 110574.0
        ho = LON0 + (GX + line[0, 0]) / (math.cos(math.radians(LAT0)) * 111320.0)
        hdem[r0:r0 + 500] = sample(hl.ravel(), ho.ravel()).reshape(GX.shape)
        cover[r0:r0 + 500] = wc(hl, ho)
    hdem = np.where(np.isnan(hdem), np.nanmin(hdem), hdem) - Y0
    hmean = hdem.reshape(hn, sub, hn, sub).mean(axis=(1, 3))
    share = lambda *classes: np.isin(cover, classes).reshape(hn, sub, hn, sub).mean(axis=(1, 3))
    urban, water, tree, crop = share(50), share(80, 90), share(10), share(40)
    hor = np.clip(np.round(hmean * 10), -32768, 32767).astype('<i2')
    # Land cover interleaved per cell (RGBA): built-up, water/wetland, tree, cropland.
    umask = np.clip(np.round(np.stack([urban, water, tree, crop], -1) * 255), 0, 255).astype(np.uint8)
    hmeta = {'x0': float(hx0), 'z0': float(hz0), 'cell': HOR_CELL, 'nx': hn, 'nz': hn}
    (OUT / 'choachi-horizon.js').write_text(
        '// Generated by tools/route/build_choachi.py — do not edit.\n'
        '// Horizon terrain from Copernicus DEM GLO-30 (© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH\n'
        '// 2014-2018, provided under COPERNICUS by the European Union and ESA). Heights in decimetres.\n'
        '// Land cover: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021)\n'
        '// processed by ESA WorldCover consortium (CC BY 4.0). cover = RGBA shares: built, water, tree, crop.\n'
        f'export const horizon={{...{json.dumps(hmeta)},data:\'{base64.b64encode(hor.tobytes()).decode()}\','
        f'cover:\'{base64.b64encode(umask.tobytes()).decode()}\'}}\n')
    print(f'horizon grid {hn}x{hn} @ {HOR_CELL} m, built {(urban > .5).sum()} water {(water > .5).sum()} '
          f'tree {(tree > .5).sum()} crop {(crop > .5).sum()} cells, '
          f'range {hmean.min()+Y0:.0f}..{hmean.max()+Y0:.0f} m', file=sys.stderr)


if __name__ == '__main__':
    main()
