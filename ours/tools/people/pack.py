"""Everybody into one file and two pictures: public/models/people.bin, people-colour.avif, people-normal.avif, and the small set for phones.
  python tools/people/pack.py            (after person.py all and campesino.py)"""
import json, os, sys
import numpy as np
from PIL import Image
from hems import fit_hem
OUT = os.environ.get('PEOPLE_OUT', 'temp/people/out'); TO = sys.argv[1] if len(sys.argv) > 1 else 'public/models'
ORDER = ['campesino', 'senora', 'muchacho', 'paletero', 'policia', 'conductor', 'vendedora', 'ciclista', 'ciclista-mujer', 'mensajero', 'finquero']
COLS, ROWS = 4, 3
def cell(i): return i % COLS, i // COLS
def person(name, i, drop=False):
    b = open(f'{OUT}/{name}/{name}.person', 'rb').read(); n = int(np.frombuffer(b, '<u4', 2)[1]); head = json.loads(b[8:8 + n]); data = fit_hem(head, b[8 + n:]); blob = b''; x, y = cell(i)
    size = dict(pos=8, uv=4, bone=4, weight=4); levels = []
    for l in head['levels'][1 if drop else 0:]:
        new = dict(n=l['n'], tris=l['tris'])
        for k in ('pos', 'uv', 'bone', 'weight', 'index'):
            a = data[l[k]:l[k] + (l['n'] * size[k] if k != 'index' else l['tris'] * 6)]
            if k == 'uv':
                u = np.frombuffer(a, '<u2').reshape(-1, 2) / 65535; u = (u + [x, y]) / [COLS, ROWS]; a = np.round(u * 65535).astype('<u2').tobytes()
            while len(blob) % 4: blob += b'\0'
            new[k] = len(blob); blob += a
        levels.append(new)
    if drop: levels.insert(0, levels[0])
    head['levels'] = levels; h = json.dumps(head, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    return np.array([0x4e534550, len(h)], '<u4').tobytes() + h + blob
def pack(file, drop, names):
    index, blob = [], b''
    for i, n in names:
        p = person(n, i, drop); p += b'\0' * (-len(p) % 4); index.append([n, len(blob), len(p)]); blob += p
    h = json.dumps(index).encode(); h += b' ' * (-len(h) % 4); open(f'{TO}/{file}', 'wb').write(np.array([0x4b4c4f46, len(h)], '<u4').tobytes() + h + blob); return len(blob)
def area(a, w, h): return np.asarray(Image.fromarray(a).resize((w, h), Image.BOX))
def pictures(size, names, tag):
    W, H = size // COLS, size // ROWS; col = np.zeros((size, size, 4), np.uint8); nrm = np.zeros((size, size, 4), np.uint8); nrm[..., :3] = 128; nrm[..., 3] = 255; col[..., 3] = 255
    for i, n in names:
        x, y = cell(i); top = size - round((y + 1) * size / ROWS); h = size - round(y * size / ROWS) - top; box = (slice(top, top + h), slice(x * W, x * W + W))
        for kind, to in (('colour', col), ('normal', nrm)):
            a = Image.open(f'{OUT}/{n}/{n}-{kind}.png').convert('RGBA'); a = np.asarray(a, np.float32) / 255
            if kind == 'colour': a = np.concatenate([a[..., :3] ** 2.2, a[..., 3:]], -1)
            small = np.stack([np.asarray(Image.fromarray(a[..., k]).resize((W, h), Image.LANCZOS if kind == 'colour' and k < 3 else Image.BOX)) for k in range(4)], -1).clip(0, 1)
            if kind == 'colour': small[..., :3] **= 1 / 2.2
            else: v = small[..., :3] * 2 - 1; small[..., :3] = v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6) * .5 + .5
            to[box] = np.round(small * 255)
    Image.fromarray(col).save(f'{TO}/people{tag}-colour.avif', quality=72 if not tag else 66, subsampling='4:2:0', speed=4); Image.fromarray(nrm).save(f'{TO}/people{tag}-normal.avif', quality=80 if not tag else 74, subsampling='4:4:4', speed=4)
if __name__ == '__main__':
    names = [(i, n) for i, n in enumerate(ORDER) if os.path.exists(f'{OUT}/{n}/{n}.person')]
    pack('people.bin', False, names); pack('people-lite.bin', True, names); pictures(2048, names, ''); pictures(1024, names, '-lite')
    import gzip
    for f in ('people.bin', 'people-colour.avif', 'people-normal.avif', 'people-lite.bin', 'people-lite-colour.avif', 'people-lite-normal.avif'):
        b = open(f'{TO}/{f}', 'rb').read(); print(f'{f}: {len(b) / 1e6:.2f} MB, packed {len(gzip.compress(b)) / 1e6:.2f} MB')
