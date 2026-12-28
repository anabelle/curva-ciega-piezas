# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""A car of the game (.car, written by tools/car/glb_mat_to_car.py) as a GLB: one body and four wheels that can be turned, one material a finish.
  uv run car_to_glb.py in.car out.glb [--paint '#8c2f24'] [--credit "Title by author, CC BY 4.0"]
  --unbadge renault-duster (needs --with scipy): without the maker's marks, for the cars in unbadge.py
The .car keeps a finish and how open to the sky each point is; the first becomes a material with a name, the second a vertex colour."""
import argparse, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from glb import Glb, unit, linear

# As src/motor.js paints them (finishColor), linear: name, colour, roughness, metal.
FINISH = {0: ('paint', None, .32, 0.), 1: ('glass', (.025, .038, .049), .06, 0.), 2: ('gloss black', (.032, .035, .042), .25, 0.), 3: ('black plastic', (.021, .022, .026), .8, 0.),
          4: ('alloy', (.38, .395, .427), .35, .8), 5: ('chrome', (.58, .584, .589), .12, 1.), 6: ('tyre', (.072, .071, .074), .92, 0.), 7: ('red lens', (.39, .009, .023), .2, 0.),
          8: ('tail light', (.54, .014, .028), .2, 0.), 9: ('tail light, bright', (.54, .014, .028), .2, 0.), 10: ('headlamp', (.74, .81, .94), .1, 0.), 11: ('white', (.91, .891, .813), .6, 0.),
          12: ('blue', (.02, .197, .54), .6, 0.), 13: ('amber lens', (.95, .634, .038), .25, 0.), 14: ('carbon', (.053, .056, .064), .35, 0.), 15: ('rim', (.126, .14, .164), .4, .8),
          16: ('red metal', (.74, .053, .015), .4, .2), 17: ('steel', (.23, .22, .21), .45, .8), 18: ('dark trim', (.092, .091, .088), .85, 0.), 19: ('cabin black', (.018, .021, .023), .9, 0.),
          20: ('cabin cloth', (.39, .357, .293), .95, 0.), 21: ('number plate', (.80, .58, .035), .7, 0.), 22: ('wood', (.16, .085, .04), .9, 0.), 23: ('fique sacks', (.60, .50, .34), .95, 0.), 24: ('plastic sacks', (.80, .79, .74), .8, 0.)}

def read(path):
    b = open(path, 'rb').read(); magic, = struct.unpack_from('<I', b); head = struct.unpack_from('<6f', b, 4); per = 12000.; p = 28
    if magic == 0x32525453: per, = struct.unpack_from('<f', b, 28); p = 32
    elif magic != 0x31525453: raise SystemExit('not a .car file: ' + path)
    groups = []
    for _ in range(2):
        n, i = struct.unpack_from('<2I', b, p); v = np.frombuffer(b, '<i2', n * 8, p + 8).reshape(n, 8); p += 8 + n * 16
        groups.append((v, np.frombuffer(b, '<u4', i, p).reshape(-1, 3))); p += i * 4
    return head, per, groups

def convert(src, out, paint='#9c0f14', credit='', extras=None, edit=None):
    (track, rear_r, front_r, rear, front, _), per, groups = read(src)
    if edit: groups = edit(per, groups)
    g = Glb(credit, extras); made = {}
    def material(code):
        if code not in made:
            name, colour, rough, metal = FINISH.get(code, ('other', (.11, .11, .11), .8, 0.))
            if colour is None: colour = linear([int(paint[i:i + 2], 16) / 255 for i in (1, 3, 5)])
            made[code] = g.material(name, colour, rough, metal, extensions={'KHR_materials_clearcoat': {'clearcoatFactor': .8, 'clearcoatRoughnessFactor': .06}}) if code == 0 else g.material(name, colour, rough, metal)
            if code == 0: g.j['extensionsUsed'] = ['KHR_materials_clearcoat']
        return made[code]
    def mesh(name, v, tri):
        # The game drives towards -z; here the front looks at +z, as glTF asks.
        turn = np.array([-1, 1, -1.]); p = (v[:, :3] / per * turn).astype('f4'); n = unit(v[:, 3:6] * turn).astype('f4')
        shade = np.clip(np.rint(255 * (.088 + .912 * (np.clip(v[:, 7], 0, 255) / 255) ** .907)), 0, 255).astype('u1'); c = np.repeat(shade[:, None], 3, 1)
        code = v[tri[:, 0], 6]
        return g.mesh(name, [(material(int(k)), tri[code == k], {'POSITION': p, 'NORMAL': n, 'COLOR_0': c}) for k in np.unique(code)])
    root = g.node(os.path.basename(out)[:-4]); body = mesh('body', *groups[0]); wheel = mesh('wheel', *groups[1]); g.node('body', root, mesh=body)
    for name, s, z, r in (('wheel front left', 1, -front, front_r), ('wheel front right', -1, -front, front_r), ('wheel rear left', 1, -rear, rear_r), ('wheel rear right', -1, -rear, rear_r)):
        # The hub looks outwards at -x in the turned frame: the left side (+x) goes half a turn round.
        g.node(name, root, mesh=wheel, translation=[round(s * track, 5), round(r, 5), round(z, 5)], rotation=[0, 1, 0, 0] if s > 0 else [0, 0, 0, 1], scale=[1, round(r / rear_r, 5), round(r / rear_r, 5)])
    g.save(out); return sum(len(t) for _, t in groups) + 3 * len(groups[1][1]), sorted(made)

if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('src'); a.add_argument('out'); a.add_argument('--paint', default='#9c0f14'); a.add_argument('--credit', default=''); a.add_argument('--unbadge'); a = a.parse_args(); edit = None
    if a.unbadge:
        from unbadge import unbadge
        edit = lambda per, groups: unbadge(a.unbadge, per, groups)
    print(convert(a.src, a.out, a.paint, a.credit, edit=edit))
