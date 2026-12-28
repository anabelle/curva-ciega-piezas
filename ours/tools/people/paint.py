"""Colour, relief and gloss of skin, wool, cloth, rubber, felt and hair, worked out per texel on the dense mesh. Colours are linear."""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
import human as H
from garments import noise

def lin(c): c = np.asarray(c, float); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def hexa(h): return lin(np.array([h >> 16 & 255, h >> 8 & 255, h & 255]) / 255)
def picture(path, size=None):
    i = Image.open(path).convert('RGBA'); i = i.resize((size, size), Image.LANCZOS) if size else i
    a = np.asarray(i, float) / 255; return np.concatenate([lin(a[..., :3]), a[..., 3:]], -1)
def sample(img, uv):
    h, w = img.shape[:2]; x, y = uv[:, 0] % 1 * w - .5, (1 - uv[:, 1] % 1) * h - .5
    f = lambda a: map_coordinates(a, [y, x], order=1, mode='nearest')
    return f(img) if img.ndim == 2 else np.stack([f(img[..., k]) for k in range(img.shape[2])], -1)
def ease(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mixc(a, b, t): return a + (b - a) * np.asarray(t)[..., None]
def lum(c): return c[..., :3] @ [.2126, .7152, .0722]
def dirt(p, c, high=.35, amount=.8, colour=0x8b7355, seed=5):
    """Dust and dried mud climbing from the ground."""
    y = p['pos'][:, 1]; n = noise(p['pos'], 9, seed); m = noise(p['pos'], 34, seed + 1)
    k = np.clip((1 - y / high) * 1.25 + .5 * n + .25 * m - .25, 0, 1) * amount
    return mixc(c, hexa(colour) * (1 + .18 * m)[:, None], k), k

class Skin:
    """A skin mixed from the CC0 ones; `tone`: the mean colour wanted on the face."""
    def __init__(self, mix, tone, relief=.0007, detail='old_caucasian_male', grey=0., stubble=0., tache=0., brow=None, hair=0x15110f):
        f = lambda n: picture(next(iter(sorted(__import__('glob').glob(f'{H.ASSETS}/skins/{n}/*.png')))))[..., :3]
        a = sum(k * f(n) for n, k in mix.items()); self.tone, self.grey, self.stubble, self.hair, self.tache = hexa(tone), grey, stubble, hexa(hair), tache
        cheek = a[1120:1180, 1700:1760].reshape(-1, 3).mean(0); self.map = a * (.75 * self.tone / cheek + .25 * self.tone.mean() / cheek.mean())
        g = lum(self.map)[..., None]; self.map = g * (self.tone / lum(self.tone)) * .7 + self.map * .3
        d = lum(f(detail)); d = np.log(d + .02)
        # Pores and wrinkles: dark is deep. Three widths of line.
        self.h = relief * (.5 * np.tanh(4 * (d - gaussian_filter(d, 1.6))) + 1. * np.tanh(3 * (gaussian_filter(d, .8) - gaussian_filter(d, 5))) + .8 * np.tanh(2 * (gaussian_filter(d, 3) - gaussian_filter(d, 14))))
        self.brow = brow
    def __call__(self, p):
        c = sample(self.map, p['uv0']); h = sample(self.h, p['uv0']); x, y, z = p['home'].T; n = p['pos']
        fine = noise(n, 60, 11, 2); wide = noise(n, 16, 12, 2)
        c = c * (1 + .10 * wide + .05 * fine)[:, None]
        # Blood under the skin: nose, ears, cheeks, knuckles.
        red = p['red']; c = c * (1 + red[:, None] * np.array([.07, -.05, -.06]))
        # The rim of the lids: lashes make it dark.
        c = mixc(c, hexa(0x1c120d), p['rim'] * .85)
        rough = np.full(len(c), .52) - .13 * p['oily'] + .06 * wide
        c = c * (.86 + .14 * ease(0, .5, p['open']))[:, None]
        g = lum(c)
        streak = noise(n * [3, .6, 3], 330, 15, 2); hc = mixc(self.hair * (1 + .5 * streak)[:, None], hexa(0x8f8a82) * (1 + .3 * streak)[:, None], np.clip(self.grey + .35 * streak, 0, 1))
        c = mixc(c, hc, np.clip(p['scalp'] * 1.15 + .15 * streak * (p['scalp'] > .05), 0, .93)); h = h + .0006 * streak * p['scalp']
        if self.tache: c = mixc(c, hc * .8, p['lip'] * self.tache * np.clip(.85 + .3 * streak, 0, 1))
        if self.stubble:
            s = np.clip(np.random.default_rng(3).random(len(c)) * 1.1 - .1 + .15 * wide, 0, 1) * p['beard']; c = mixc(c, self.hair * 1.6 + .06 * self.grey, s * self.stubble)
        if 'brow' in p: c = mixc(c, self.hair * (1 + .8 * fine)[:, None], p['brow']); h = h + .0005 * p['brow']
        return dict(colour=c, height=h + p.get('lines', 0) + .00010 * noise(n, 1200, 14, 1), rough=rough)

def eye(path=f'{H.ASSETS}/eyes/materials/brown_eye.png', dark=.55):
    m = picture(path)[..., :3]; i = m @ [1., 0, 0] / np.maximum(m.sum(-1), 1e-6)
    def f(p):
        c = sample(m, p['uv0']); iris = np.clip((c[:, 0] / np.maximum(c[:, 2], 1e-4) - 1.6) / 2, 0, 1)
        white = c * np.array([1.15, 1.06, .98]); c = np.where(iris[:, None] > .5, lum(c)[:, None] * np.array([4.2, 2.6, 1.6]) + .010, white)
        return dict(colour=c * (.6 + .4 * ease(.0, .4, p['open']))[:, None], rough=.12, shade=np.clip(.25 + p['open'], 0, 1))
    return f

def wool(base, stripes, size, light=.0, seed=2, trim=None):
    """stripes: [(which border: 'z' or 'x', metres from the edge, width, colour)]."""
    w, l = size
    def f(p):
        u, v = p['cloth'].T; n = noise(p['pos'], 5, seed); q = np.stack([u * 1.0, v * 1.0, 0 * u], 1)
        fleck = noise(q, 620, seed + 1, 2); yarn = noise(q * [1, 7, 1], 90, seed + 2, 2); tuft = noise(q, 150, seed + 3, 3)
        c = hexa(base) * (1 + .09 * n + .12 * fleck + .12 * yarn)[:, None]; marl = noise(q * [1, 2.2, 1], 480, seed + 7, 2); c = c * (1 + .15 * np.tanh(1.6 * marl))[:, None]
        c = mixc(c, hexa(0xb9a68c), np.clip(noise(q * [1, 3, 1], 420, seed + 9, 1) - .75, 0, 1) * .5)                     # pale fibres in it
        wob = .0025 * noise(q, 12, seed + 4, 2)
        for side, at, wide, colour in stripes:
            e = (l / 2 - np.abs(v) if side == 'z' else w / 2 - np.abs(u)) + wob
            c = mixc(c, hexa(colour) * (1 + .22 * fleck + .16 * yarn)[:, None], ease(wide / 2 + .002, wide / 2 - .002, np.abs(e - at)))
        if trim is not None: c = mixc(c, hexa(trim) * (1 + .25 * yarn)[:, None], ease(.017, .014, p['hole'])); 
        edge = np.minimum(l / 2 - np.abs(v), w / 2 - np.abs(u))
        c = c * (1 - .16 * ease(.02, 0, edge))[:, None]
        c, k = dirt(p, c, .75, .10)
        h = .0011 * tuft + .0005 * fleck + .0004 * marl + .0014 * ease(.016, .011, p['hole']) + .0007 * ease(.022, .012, edge) + .0004 * yarn
        return dict(colour=c * (.55 + .45 * ease(0, .45, p['open']))[:, None], height=h, rough=.96)
    return f

def cloth(base, pattern=None, detail=None, worn=.35, seed=8, mud=.35, mudto=.5, relief=.0010, rough=.9, extra=None):
    """Woven clothes. detail: a picture of the CC0 piece whose seams, pockets and buttons are kept as relief."""
    d = None
    if detail:
        a = np.log(lum(picture(detail)[..., :3]) + .03); d = np.tanh(2.2 * (gaussian_filter(a, 1) - gaussian_filter(a, 9)))
    def f(p):
        n = noise(p['pos'], 7, seed); m = noise(p['pos'], 420, seed + 1, 2); q = p['pos']
        c = np.broadcast_to(hexa(base), (len(n), 3)) * (1 + .10 * n + .08 * m)[:, None]
        if pattern: c = pattern(p, c)
        s = sample(d, p['uv0']) if d is not None else 0 * n
        c = c * (1 + .45 * np.minimum(0, s) + .2 * np.maximum(0, s))[:, None]
        # Paler where it rubs: outward folds, knees.
        w = np.clip((p['open'] - .78) / .2 + .5 * n, 0, 1) * worn + p.get('rub', 0) * worn * .8
        g = lum(c); c = mixc(c, (g * 1.5 + .05)[:, None] * np.array([1.04, 1., .92]), np.clip(w, 0, 1) * .55)
        c, k = dirt(p, c, mudto, mud)
        h = relief * .5 * s + .00035 * m + .0008 * noise(q, 26, seed + 3, 2) * p.get('crumple', 1)
        if extra: c, h = extra(p, c, h)
        return dict(colour=c * (.5 + .5 * ease(0, .45, p['open']))[:, None], height=h, rough=rough)
    return f

def checks(colour, step=.011, wide=.0018, second=None):
    def f(p, c):
        u, v = p['metric'].T
        a = np.maximum(ease(wide, wide * .5, np.abs(u / step - np.round(u / step)) * step), ease(wide, wide * .5, np.abs(v / step - np.round(v / step)) * step))
        return mixc(c, hexa(colour), a * .7)
    return f

def rubber(base=0x26272a, mud=0x968269, high=.13, amount=.9, seed=20):
    def f(p):
        n = noise(p['pos'], 11, seed); m = noise(p['pos'], 70, seed + 1); c = hexa(base) * (1 + .25 * n + .1 * m)[:, None]
        scuff = np.clip(noise(p['pos'] * [1, 2.5, 1], 45, seed + 2) - .75, 0, 1); c = mixc(c, hexa(0x5b5a55), scuff * .6)
        c = mixc(c, hexa(0x6e6656), .10 + .10 * np.clip(n, 0, 1))                         # a film of dust
        c, k = dirt(p, c, high, amount, mud, seed + 3)
        return dict(colour=c * (.5 + .5 * ease(0, .5, p['open']))[:, None], height=.0009 * k * (m + n) + .0002 * m, rough=.38 + .5 * k + .12 * np.clip(n, 0, 1))
    return f

def felt(base, sweat=.5, seed=30, band=False):
    def f(p):
        n = noise(p['pos'], 14, seed); m = noise(p['pos'], 500, seed + 1, 2); y = p['at'][:, 1]; c = hexa(base) * (1 + .16 * n + .14 * m)[:, None]
        if not band:
            c = mixc(c, c * 1.55 + .012, np.clip(p['nrm'][:, 1], 0, 1) * (.55 + .3 * n))      # faded by the sun, dusty on top
            c = c * (1 - sweat * np.exp(-((y - .03 - .006 * n) / .011) ** 2))[:, None]
        else: c = c * (1 + .12 * np.sin(y * 2 * np.pi / .0016))[:, None]
        return dict(colour=c * (.55 + .45 * ease(0, .5, p['open']))[:, None], height=.00025 * m + .0006 * n, rough=.93)
    return f

def wood(base=0x8b7055, seed=40):
    def f(p):
        a = p['at']; g = noise(a * [9, .8, 9], 16, seed); k = noise(a, 9, seed + 1); c = hexa(base) * (1 + .3 * g + .15 * k)[:, None]
        grip = np.exp(-((a[:, 1] - .1) / .16) ** 2); c = mixc(c, c * .75, grip)
        return dict(colour=c, height=.0008 * g + .0016 * k, rough=.75 - .25 * grip)
    return f

def strands(colour, grey=.3, n=11, seed=50, wave=.12, fine=.03):
    """Alpha of a tuft: some hairs from the root (v=0) to the tip, each with its own way."""
    def f(p):
        x, y = p['card2'].T; k = p['tuft'].round().astype(int); a = np.zeros(len(x)); tone = np.zeros(len(x))
        for i in range(n):
            r = np.random.default_rng(seed + i * 31).random((k.max() + 1, 7))[k]
            x0 = .08 + .84 * (i + r[:, 0]) / n; end = .62 + .38 * r[:, 1]; bend = (r[:, 2] - .5) * wave * 2.4 + (x0 - .5) * .1
            at = x0 + bend * y * y + .025 * np.sin(y * 7 + r[:, 3] * 6); w = (fine + .7 * fine * r[:, 4]) * np.sqrt(np.clip(1 - (y / end) ** 2.5, 0, 1))
            m = np.clip((w - np.abs(x - at)) / (.4 * fine) + .5, 0, 1); tone = np.where(m > a, r[:, 5], tone); a = np.maximum(a, m)
        c = np.where((tone < grey)[:, None], hexa(0xa8a298), hexa(colour)) * (.65 + .5 * tone)[:, None] * (.6 + .5 * y)[:, None]
        return dict(colour=np.c_[c, a], rough=.55, shade=np.full(len(x), .85))
    return f
