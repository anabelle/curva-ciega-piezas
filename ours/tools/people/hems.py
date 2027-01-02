"""Relax the folds a hanging elbow pressed into a shirt during simulation."""
from struct import pack_into, unpack_from

# Material including tint, centre, half width and bottom of the armhole.
CUT = {
    'muchacho': (20, .018, .166, 1.17),
    'conductor': (20, -.025, .19, 1.17),
    'policia': (11, .023, .195, 1.18),
    'finquero': (19, .02, .17, 1.14),
}


def tuck_back(head, data):
    """The senora's blouse came out through the back of her cardigan: its back goes 3.5 cm further in, where nobody sees it."""
    data = bytearray(data)
    for level in {level['pos']: level for level in head['levels']}.values():
        for i in range(level['n']):
            if data[level['weight'] + i * 4 + 3] != 4:
                continue
            pos = level['pos'] + i * 8 + 2
            y, z = unpack_from('<hh', data, pos)
            back = max(0, min(1, (.06 - z / 16000) / .06)) * max(0, min(1, (1.33 - y / 16000) / .05))
            pack_into('<h', data, pos + 2, z + round(.035 * back * 16000))
    return data


def fit_hem(head, data):
    """Run after simplification so the atlas, seams and triangle budget stay put."""
    if head['name'] == 'senora':
        return tuck_back(head, data)
    if head['name'] not in CUT:
        return data
    material, centre, width, underarm = CUT[head['name']]
    arms = {i for i, name in enumerate(head['bones']) if name.startswith(('arm', 'fore', 'hand'))}
    data = bytearray(data)
    # On phones, the first two levels share one mesh.
    for level in {level['pos']: level for level in head['levels']}.values():
        for i in range(level['n']):
            w = level['weight'] + i * 4
            if data[w + 3] != material:
                continue
            b = level['bone'] + i * 4
            if data[b] in arms:
                continue
            pos = level['pos'] + i * 8
            x, y = unpack_from('<hh', data, pos)
            side = x / 16000 - centre
            excess = abs(side) - width
            if excess <= 0:
                continue
            taper = max(0, min(1, (underarm - y / 16000) / .065))
            inward = excess * .86 * taper * (1 if side > 0 else -1)
            pack_into('<h', data, pos, x - round(inward * 16000))
    return data
