# Convert a glTF car with named materials into Strada's .car format. Material names map
# to finish codes through a JSON file; wheels are the triangles of the wheel materials,
# split into four by position. See glb_to_car.py for the .car layout and frame.
#
#   uv run --with numpy python tools/car/glb_mat_to_car.py in.glb out.car \
#       --map tools/car/maps/r4-maxipub.json --length 3.66
import argparse, json, os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from inspect_glb import load, primitives

ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--map', required=True)
ap.add_argument('--normals', choices=['source', 'rebuilt'], help="overrides the map's choice")
ap.add_argument('--length', type=float, required=True, help='real body length, m')
ap.add_argument('--decimate', type=float, default=0, help='keep this share of triangles per part (pyfqmr, position-welded); for heavy models whose split vertices defeat gltf-transform')
a = ap.parse_args()
cfg = json.load(open(a.map))
codes, wheel_codes, default = cfg['codes'], cfg['wheel'], cfg.get('default', 18)
drop = set(cfg.get('drop', []))

j, b = load(a.src)
P, N, T, C, W = [], [], [], [], []
unknown = {}
# "by": "node" maps codes by the mesh's parent node name (part names) instead of material.
# "tex_dark": {"codes": [0], "below": .22, "to": 3} turns triangles of those codes whose
# base-colour texture is dark into another code (painted-on grilles, pillars, handles).
by_node = cfg.get('by') == 'node'
tex_dark = cfg.get('tex_dark')
def uv_images():
    import io
    from PIL import Image
    from inspect_glb import walk, accessor
    cache = {}
    for _, n, _, _ in walk(j):
        if 'mesh' not in n: continue
        for prim in j['meshes'][n['mesh']]['primitives']:
            uv = prim['attributes'].get('TEXCOORD_0')
            mat = j['materials'][prim['material']] if 'material' in prim else {}
            tex = mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')
            if uv is None or tex is None:
                yield None, None; continue
            src = j['textures'][tex['index']]['source']
            if src not in cache:
                v = j['bufferViews'][j['images'][src]['bufferView']]; o = v.get('byteOffset', 0)
                cache[src] = np.asarray(Image.open(io.BytesIO(b[o:o + v['byteLength']])).convert('RGB'), dtype=np.float32) / 255
            yield accessor(j, b, uv).astype(np.float64), cache[src]
uvs = uv_images() if tex_dark else None
_b = np.array([[p_.min(0), p_.max(0)] for path_, mat_, p_, _n, _i in primitives(j, b) if len(p_) and (path_.split('/')[-2] if by_node else mat_.get('name', 'none')) not in drop])
CENTRE, doubled = (_b[:, 0].min(0) + _b[:, 1].max(0)) / 2, 0
for path, mat, pw, nw, idx in primitives(j, b):
    uv, img = next(uvs) if uvs else (None, None)
    name = path.split('/')[-2] if by_node else mat.get('name', 'none')
    if name in drop:
        continue
    base = sum(len(p) for p in P)
    tri = idx.reshape(-1, 3).astype(np.int64)
    # "mirror": parts the author modelled on one side only (door glass): add the other side.
    if any(q_ in cfg.get('mirror', []) for q_ in path.split('/')):
        m_ = np.array([-1., 1, 1]); n_ = len(pw)
        pw = np.concatenate([pw, (pw - CENTRE * [1, 0, 0]) * m_ + CENTRE * [1, 0, 0]])
        if nw is not None: nw = np.concatenate([nw, nw * m_])
        if uv is not None: uv = np.concatenate([uv, uv])
        tri = np.concatenate([tri, tri[:, [0, 2, 1]] + n_])
    # Double-sided exports hold every triangle twice, back to back: the copies flicker against each
    # other and simplify into two different crumpled skins. Keep the copy facing away from the car's
    # middle; the paint shader lights either side.
    _, wd = np.unique(np.round(pw / (np.ptp(pw, 0).max() * 1e-6 + 1e-12)).astype(np.int64), axis=0, return_inverse=True)
    _, pair, cnt = np.unique(np.sort(wd.ravel()[tri], 1), axis=0, return_inverse=True, return_counts=True); pair = pair.ravel()
    if (cnt > 1).sum() > .05 * len(tri):
        fv = np.cross(pw[tri[:, 1]] - pw[tri[:, 0]], pw[tri[:, 2]] - pw[tri[:, 0]])
        away = np.einsum('ni,ni->n', fv, pw[tri].mean(1) - CENTRE) > 0
        o_ = np.lexsort((~away, pair)); st = np.r_[True, pair[o_][1:] != pair[o_][:-1]]
        doubled += len(tri) - int(st.sum()); tri = tri[np.sort(o_[st])]
    # "whole": materials never thinned out (large smooth panels crumple).
    if a.decimate and len(tri) > 200 and uv is None and name not in cfg.get('whole', []):
        import pyfqmr
        from scipy.spatial import cKDTree
        key = np.round(pw / (np.ptp(pw, 0).max() * 1e-5 + 1e-12)).astype(np.int64)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        wv, wt = pw[first], inv.ravel()[tri]
        wt = wt[(wt[:, 0] != wt[:, 1]) & (wt[:, 1] != wt[:, 2]) & (wt[:, 0] != wt[:, 2])]
        ms = pyfqmr.Simplify(); ms.setMesh(wv, wt)
        ms.simplify_mesh(target_count=max(64, int(len(tri) * a.decimate)), aggressiveness=5, preserve_border=True, verbose=False)
        nv, nt, _ = ms.getMesh()
        src_n = nw if nw is not None else np.zeros_like(pw)
        nn = src_n[cKDTree(pw).query(nv)[1]]
        pw, nw, tri = np.asarray(nv, np.float64), nn, np.asarray(nt, np.int64)
    P.append(pw); N.append(nw if nw is not None else np.zeros_like(pw))
    t = tri + base
    T.append(t)
    # "wheel_parts": wheels share materials with the body here; only parts with one of these in their name are wheels.
    wheel = name in wheel_codes and ('wheel_parts' not in cfg or any(q_ in path.split('/')[-2] for q_ in cfg['wheel_parts']))
    code = wheel_codes[name] if wheel else codes.get(name, default)
    if not wheel and name not in codes:
        unknown[name] = unknown.get(name, 0) + len(t)
    cc = np.full(len(t), code)
    # "nodes": {"part name": code} overrides the material's code for single parts.
    if not wheel and path.split('/')[-2] in cfg.get('nodes', {}): cc[:] = cfg['nodes'][path.split('/')[-2]]
    elif not wheel and path.split('/')[-1] in cfg.get('nodes', {}): cc[:] = cfg['nodes'][path.split('/')[-1]]
    # "above": [{"name": "material_6", "y": 1.3, "to": 0}] recodes that part's triangles whose
    # centroid is above y (source units): a roof skin sharing a material with low black trim.
    for rule in cfg.get('above', []):
        if rule['name'] == name and not wheel:
            # "whole": only triangles entirely above, for a straight edge instead of a sawtooth.
            y_ = pw[t - base][:, :, 1]; cc[(y_.min(1) if rule.get('whole') else y_.mean(1)) > rule['y']] = rule['to']
    if tex_dark and not wheel and code in tex_dark['codes'] and uv is not None:
        h, w_, _ = img.shape
        # One look at the middle, or with "mean" the average over the whole triangle (honeycomb grilles).
        spots = [(p_ / 6, q_ / 6) for p_ in range(1, 6) for q_ in range(1, 6 - p_)] if tex_dark.get('mean') else [(1 / 3, 1 / 3)]
        tone = 0
        for p_, q_ in spots:
            u = np.einsum('nij,i->nj', uv[t - base], np.array([p_, q_, 1 - p_ - q_]))
            tone = tone + img[np.clip((u[:, 1] % 1) * (h - 1), 0, h - 1).astype(int), np.clip((u[:, 0] % 1) * (w_ - 1), 0, w_ - 1).astype(int)].max(1) / len(spots)
        dark = tone < tex_dark['below']
        # "nodes": {part: height} keeps it to parts, and heights (source units), that really have black trim.
        if 'nodes' in tex_dark: dark &= pw[t - base].mean(1)[:, 1] < tex_dark['nodes'].get(path.split('/')[-2], -1e9)
        cc[dark & np.isin(cc, tex_dark['codes'])] = tex_dark['to']
    # "round": [{"nodes": [...], "y":, "z":, "r":, "to": 3}] recodes what lies within r of a wheel centre (arch flares).
    for rule in cfg.get('round', []):
        if path.split('/')[-2] in rule['nodes']:
            m_ = pw[t - base]; cc[(np.hypot(m_[..., 1] - rule['y'], m_[..., 2] - rule['z']).max(1) < rule['r']) & (cc == 0)] = rule['to']
    C.append(cc); W.append(np.full(len(t), wheel))
P, N, T, C, W = map(np.concatenate, (P, N, T, C, W))
# Files with several cars: k-means on triangle centres (x,z), keep cluster `i`
# counted from the lowest x.
if 'pick' in cfg:
    k, want = cfg['pick']['k'], cfg['pick']['i']
    cen = P[T].mean(1)[:, [0, 2]]
    cent = cen[np.linspace(0, len(cen) - 1, k).astype(int)]
    cent = np.array([cen[cen[:, 0].argmin()], cen[cen[:, 0].argmax()]]) if k == 2 else cent
    for _ in range(30):
        lab = ((cen[:, None] - cent[None]) ** 2).sum(-1).argmin(1)
        cent = np.array([cen[lab == c].mean(0) for c in range(k)])
    order = np.argsort(cent[:, 0])
    keep = lab == order[want]
    print('pick: clusters', [int((lab == c).sum()) for c in order], 'keeping', want)
    T, C, W = T[keep], C[keep], W[keep]
if doubled: print('double-sided source:', doubled, 'duplicate triangles dropped')
if unknown:
    print('unmapped (default code', default, '):', unknown)

# Length along z: rotate a car modelled along x by 90° about y.
used = np.unique(T)
ext = P[used].max(0) - P[used].min(0)
if ext[0] > ext[2]:
    R = np.array([[0, 0, -1.0], [0, 1, 0], [1.0, 0, 0]]); P, N = P @ R.T, N @ R.T
    print('rotated 90° (car was modelled along x)')
# Front: headlamp code 10 sits at the nose. Put the nose at -z.
# Override with "nose": "+z" or "-z" in the map when lamps are shared front and back.
used = np.unique(T)
mid = (P[used, 2].min() + P[used, 2].max()) / 2
nose_plus = cfg['nose'] == '+z' if 'nose' in cfg else P[T[C == 10]].reshape(-1, 3)[:, 2].mean() > mid
if nose_plus:
    R = np.diag([-1.0, 1.0, -1.0]); P, N = P @ R.T, N @ R.T

# "rear": {"10": 7} recodes a lamp material shared by both ends on the back half.
for k_, to_ in cfg.get('rear', {}).items():
    C[(C == int(k_)) & ~W & (P[T].mean(1)[:, 2] > (P[used, 2].min() + P[used, 2].max()) / 2)] = to_

# Wheel materials shared with seals etc.: only the low part counts as wheel.
if 'wheel_max_y' in cfg:
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    _, wl = np.unique(np.round(P / 1e-5).astype(np.int64), axis=0, return_inverse=True); wl = wl.ravel()
    idx = np.flatnonzero(W); tw_ = wl[T[idx]]
    e = np.concatenate([tw_[:, [0, 1]], tw_[:, [1, 2]]]); n = wl.max() + 1
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(n, n)), directed=False)
    tl = lab[tw_[:, 0]]
    lo_y, hi_y = P[np.unique(T), 1].min(), P[np.unique(T), 1].max()
    cy = np.bincount(tl, weights=P[T[idx]].mean(1)[:, 1]) / np.maximum(np.bincount(tl), 1)
    low = cy[tl] < lo_y + cfg['wheel_max_y'] * (hi_y - lo_y)
    # Round from the side (dy ≈ dz) and narrower than tall: tyres, not frame rails.
    pts = P[T[idx]].reshape(-1, 3); pl = np.repeat(tl, 3); k = tl.max() + 1
    mn = np.full((k, 3), np.inf); mx = np.full((k, 3), -np.inf)
    np.minimum.at(mn, pl, pts); np.maximum.at(mx, pl, pts)
    with np.errstate(invalid='ignore'): d = mx - mn
    H = hi_y - lo_y
    with np.errstate(invalid='ignore'): round_ = (np.abs(d[:, 1] - d[:, 2]) < .25 * d[:, 1]) & (d[:, 0] < .8 * d[:, 1]) & (d[:, 1] > .2 * H) & (d[:, 1] < .6 * H)
    low &= round_[tl]
    if os.environ.get('DEBUG_WHEELS'):
        big = np.argsort(-np.bincount(tl))[:14]
        for c in big: print('comp', c, 'tris', int((tl == c).sum()), 'centre', ((mn[c] + mx[c]) / 2).round(2), 'size', d[c].round(2), 'H', round(float(H), 2))
    W[idx[~low]] = False
    C[idx[~low]] = cfg.get('wheel_material_above', 3)
body_t, body_c = T[~W], C[~W]
wt, wc = T[W], C[W]
bz = P[np.unique(body_t)][:, 2]
scale = a.length / (bz.max() - bz.min())
P = P * scale

# Wheels: quadrant by sign of x and of z relative to the middle.
cen = P[wt].mean(1)
zmid = (P[np.unique(body_t)][:, 2].max() + P[np.unique(body_t)][:, 2].min()) / 2
xmid = (P[np.unique(body_t)][:, 0].max() + P[np.unique(body_t)][:, 0].min()) / 2
quad = (cen[:, 0] > xmid).astype(int) * 2 + (cen[:, 2] > zmid).astype(int)
wheels = []
stray = np.zeros(len(wt), bool)
for q in range(4):
    # The tyre defines the wheel; wheel-material parts outside its box go to the body.
    tyre = (quad == q) & (wc == 6)
    v = P[np.unique(wt[tyre])]
    lo, hi = v.min(0) - .01, v.max(0) + .01
    inside = np.all((cen >= lo) & (cen <= hi), axis=1)
    stray |= (quad == q) & ~inside
    sel = (quad == q) & inside
    # Radius from the tyre (largest code-6 extent), robust to bolts/caps.
    wheels.append(dict(q=q, sel=sel, centre=(lo + hi) / 2, radius=(hi[1] - lo[1]) / 2))
    print('wheel', q, 'tris', int(sel.sum()), 'lo', lo.round(3), 'hi', hi.round(3))
# Source cars are often posed with the front wheels steered. Find each tyre's own axle and turn
# the wheel upright, or it wobbles when it spins.
def axle(q):
    """The direction along which the tyre is narrowest."""
    from scipy.optimize import minimize
    d_ = lambda k: np.array([1, k[0], k[1]]) / np.sqrt(1 + k[0] ** 2 + k[1] ** 2)
    g_ = [(np.ptp(q @ d_((a_, b_))), a_, b_) for a_ in np.linspace(-.6, .6, 41) for b_ in np.linspace(-.6, .6, 41)]
    return d_(minimize(lambda k: np.ptp(q @ d_(k)), min(g_)[1:], method='Nelder-Mead', options=dict(xatol=1e-6, fatol=1e-8)).x)
def onto_x(v_):
    w_ = np.cross(v_, [1, 0, 0]); s2 = w_ @ w_
    K = np.array([[0, -w_[2], w_[1]], [w_[2], 0, -w_[0]], [-w_[1], w_[0], 0]])
    return np.eye(3) + K + K @ K * ((1 - v_[0]) / s2 if s2 > 1e-14 else 0)
for w in wheels:
    q = P[np.unique(wt[w['sel'] & (wc == 6)])] - w['centre']
    M = onto_x(axle(q))
    # Some sources squash the wheel into an oval, which thumps as it rolls: make it round.
    e_ = np.abs(q @ M.T).max(0); oval = e_[1] / e_[2]
    if abs(oval - 1) > .02:
        big = max(e_[1], e_[2]); M = np.diag([1, big / e_[1], big / e_[2]]) @ M
        print('wheel', w['q'], f'was oval ({e_[1]*2:.3f} x {e_[2]*2:.3f} m): rounded')
    r_ = q @ M.T
    w['turn'], w['half'], w['radius'] = M, np.abs(r_[:, 0]).max(), np.hypot(r_[:, 1], r_[:, 2]).max()
    lean = np.degrees(np.arccos(np.clip(M[0, 0], -1, 1)))
    if lean > .1: print('wheel', w['q'], f'stood {lean:.1f} deg off its axle: trued')
# Wheel-material parts reaching outside the tyre (arch liners) stay on the body.
for w in wheels:
    q = (P[wt] - w['centre']) @ w['turn'].T
    loose = w['sel'] & (np.hypot(q[..., 1], q[..., 2]) > w['radius'] * 1.01).any(1)
    w['sel'] &= ~loose; stray |= loose
# Body-material parts wholly inside a tyre's cylinder (rims, hubs) ride with that wheel. Its box is
# not enough: the corners reach the wheel arch, and a piece of arch would spin with the wheel.
bc = P[body_t].mean(1)
moved = np.zeros(len(body_t), bool)
for w in wheels:
    q = (P[body_t] - w['centre']) @ w['turn'].T
    inside = ((np.hypot(q[..., 1], q[..., 2]) < w['radius'] * .985) & (np.abs(q[..., 0]) < w['half'] + .015)).all(1) & ~moved
    if inside.any():
        n0 = len(wt)
        wt = np.concatenate([wt, body_t[inside]])
        wc = np.concatenate([wc, np.where(body_c[inside] == 5, 4, np.where(body_c[inside] == 0, 4, body_c[inside]))])
        w['sel'] = np.concatenate([w['sel'], np.ones(inside.sum(), bool)])
        for o in wheels:
            if o is not w: o['sel'] = np.concatenate([o['sel'], np.zeros(inside.sum(), bool)])
        stray = np.concatenate([stray, np.zeros(inside.sum(), bool)])
        moved |= inside
if moved.any():
    print('body parts moved onto wheels:', int(moved.sum()), 'tris')
    body_t, body_c = body_t[~moved], body_c[~moved]
if stray.any():
    print('wheel-material parts moved to body:', int(stray.sum()), 'tris')
    body_t = np.concatenate([body_t, wt[stray]]); body_c = np.concatenate([body_c, np.full(stray.sum(), 17)])
ground = min(w['centre'][1] - w['radius'] for w in wheels)
bzc = P[np.unique(body_t)][:, 2]
shift = np.array([np.mean([w['centre'][0] for w in wheels]), ground, (bzc.min() + bzc.max()) / 2])
P -= shift
for w in wheels: w['centre'] = w['centre'] - shift
front = [w for w in wheels if w['centre'][2] < 0]; rear = [w for w in wheels if w['centre'][2] > 0]
assert len(front) == 2 and len(rear) == 2, [w['centre'] for w in wheels]
half_track = np.mean([abs(w['centre'][0]) for w in wheels])
front_z = np.mean([w['centre'][2] for w in front]); rear_z = np.mean([w['centre'][2] for w in rear])

def smooth_normals(tris, codes_, crease=cfg.get('crease', 40)):
    """Per-corner normals: area-weighted face normals of triangles that share the
    welded vertex, have the same code and lie within `crease` degrees. Simplified
    meshes carry jittery normals that make clearcoat reflections swim."""
    _, wl = np.unique(np.round(P / 2e-4).astype(np.int64), axis=0, return_inverse=True)
    wl = wl.ravel()
    fn = np.cross(P[tris[:, 1]] - P[tris[:, 0]], P[tris[:, 2]] - P[tris[:, 0]])  # length = 2*area
    unit = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12)
    cos = np.cos(np.radians(crease))
    corner_v = wl[tris].ravel()
    corner_t = np.repeat(np.arange(len(tris)), 3)
    o = np.lexsort((codes_[corner_t], corner_v))
    cv, ct = corner_v[o], corner_t[o]
    key = cv.astype(np.int64) * 64 + codes_[ct]
    starts = np.flatnonzero(np.r_[True, key[1:] != key[:-1]])
    ends = np.r_[starts[1:], len(key)]
    out = np.zeros((len(corner_v), 3))
    for s_, e_ in zip(starts, ends):
        ts = ct[s_:e_]
        if len(ts) == 1:
            out[o[s_]] = unit[ts[0]]; continue
        u = unit[ts]
        near = (u @ u.T) > cos                       # (k,k)
        acc = near.astype(float) @ fn[ts]
        acc /= np.linalg.norm(acc, axis=1, keepdims=True) + 1e-12
        out[o[s_:e_]] = acc
    return out.reshape(-1, 3, 3)

def occlusion(pos, nrm):
    up = np.clip(nrm[:, 1] * .5 + .5, 0, 1)
    height = np.clip(pos[:, 1] / 1.2, 0, 1)
    return np.clip(255 * (.45 + .3 * up + .25 * height), 22, 255).astype(np.int16)

# Units per metre: 12000 (STR1) unless the vehicle reaches past 2.7 m (STR2).
UNIT = min(12000, int(32700 / max(1e-6, np.abs(P[np.unique(np.concatenate([body_t.ravel(), wt.ravel()]))] - [0, 0, 0]).max())))
print('units per metre', UNIT, 'STR2' if UNIT < 12000 else 'STR1')

def group(tris, codes_, centre=None):
    # Drop triangles that collapse once positions are quantised.
    q = np.round((P[tris] - (0 if centre is None else centre)) * UNIT)
    face = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    ok = (face ** 2).sum(1) > 0
    tris, codes_, face = tris[ok], codes_[ok], face[ok]
    nrm = smooth_normals(tris, codes_)                       # (n,3,3)
    # "normals": "source" keeps the artist's own shading where the file has it: thin panels with
    # sculpted creases crumple when their normals are guessed back from the triangles.
    if (a.normals or cfg.get('normals')) == 'source' and centre is None:
        own = N[tris]; l_ = np.linalg.norm(own, axis=-1, keepdims=True)
        nrm = np.where(l_ > .5, own / np.maximum(l_, 1e-9), nrm)
    # Fallbacks: source normal, then the face normal.
    src = N[tris]
    src_len = np.linalg.norm(src, axis=-1, keepdims=True)
    fu = face / np.linalg.norm(face, axis=1, keepdims=True)
    fu3 = np.repeat(fu[:, None], 3, 1)
    bad = np.linalg.norm(nrm, axis=-1, keepdims=True) < .5
    nrm = np.where(bad, np.where(src_len > .5, src / np.maximum(src_len, 1e-9), fu3), nrm)
    # Outward = the side the source normals point to.
    flip = (np.einsum('nij,nij->ni', nrm, src) < 0).sum(1) >= 2
    nrm[flip] *= -1
    nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
    # Winding follows the normals (front faces counter-clockwise).
    wrong = np.einsum('ni,ni->n', face, nrm.sum(1)) <= 0
    tris = tris.copy(); tris[wrong] = tris[wrong][:, [0, 2, 1]]
    nrm[wrong] = nrm[wrong][:, [0, 2, 1]]
    # Slivers whose corner normals cancel out take the plain face normal.
    fu3[wrong] *= -1
    weak = np.einsum('ni,ni->n', fu3[:, 0], nrm.sum(1)) < .15
    nrm[weak] = fu3[weak]
    flat = tris.ravel()
    pos = P[flat].copy()
    if centre is not None: pos -= centre
    nrm = nrm.reshape(-1, 3)
    v = np.zeros((len(flat), 8), np.int16)
    v[:, :3] = np.clip(np.round(pos * UNIT), -32767, 32767)
    v[:, 3:6] = np.round(nrm * 32000)   # Strada stores normals at 32000/32767
    v[:, 6] = np.repeat(codes_, 3)
    if centre is None: v[:, 7] = occlusion(pos, nrm)
    else: v[:, 7] = np.clip(255 * (.55 + .45 * (nrm[:, 1] * .5 + .5)), 22, 255).astype(np.int16)   # wheel: no height term
    # Share identical vertices again (flat expansion only to keep codes per triangle).
    uniq, inv = np.unique(v, axis=0, return_inverse=True)
    return uniq, inv.ravel().astype(np.uint32)

# Spatial order so dents touch compact buffer ranges (PanelDamage uploads ranges).
cb = P[body_t].mean(1)
o = np.lexsort((cb[:, 0], cb[:, 1], np.floor(cb[:, 2] / .25)))
body_t, body_c = body_t[o], body_c[o]
tw = max(front, key=lambda w: w['centre'][0])          # front right: outer face +x
bv, bi = group(body_t, body_c)
if not np.allclose(tw['turn'], np.eye(3), atol=1e-4):
    keep_ = np.unique(wt[tw['sel']]); new_ = np.full(len(P), -1); new_[keep_] = len(P) + np.arange(len(keep_))
    P = np.concatenate([P, (P[keep_] - tw['centre']) @ tw['turn'].T + tw['centre']]); N = np.concatenate([N, N[keep_] @ tw['turn'].T])
    wt = wt.copy(); wt[tw['sel']] = new_[wt[tw['sel']]]
wv, wi = group(wt[tw['sel']], wc[tw['sel']], centre=tw['centre'])

radius_r = np.mean([w['radius'] for w in rear]); radius_f = np.mean([w['radius'] for w in front])
if abs(radius_r - radius_f) < .006: radius_r = radius_f = (radius_r + radius_f) / 2   # same tyre all round
tail = P[np.unique(body_t)][:, 2].max()
head = [half_track, radius_r, radius_f, rear_z, front_z, tail]
with open(a.out, 'wb') as f:
    f.write(struct.pack('<I', 0x31525453 if UNIT == 12000 else 0x32525453)); f.write(struct.pack('<6f', *head))
    if UNIT != 12000: f.write(struct.pack('<f', UNIT))
    for v, idx in ((bv, bi), (wv, wi)):
        f.write(struct.pack('<2I', len(v), len(idx))); f.write(v.tobytes()); f.write(idx.tobytes())
bb = P[np.unique(body_t)]
print('scale', round(scale, 4), 'header', [round(float(x), 3) for x in head])
print('wheelbase', round(rear_z - front_z, 3), 'body size', (bb.max(0) - bb.min(0)).round(3), 'nose', round(float(bb[:, 2].min()), 3))
print('body tris', len(body_t), 'verts', len(bv), '| wheel tris', int(tw['sel'].sum()), 'verts', len(wv))
u, c = np.unique(body_c, return_counts=True); print('body codes', dict(zip(u.tolist(), c.tolist())))
u, c = np.unique(wc[tw['sel']], return_counts=True); print('wheel codes', dict(zip(u.tolist(), c.tolist())))
