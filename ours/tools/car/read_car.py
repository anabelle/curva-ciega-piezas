# Read a Strada .car file: header, body/wheel bounds, material-code histogram.
# python tools/car/read_car.py public/models/0-lite.car
import struct, sys
import numpy as np

def read(path):
    b = open(path, 'rb').read()
    assert struct.unpack_from('<I', b, 0)[0] == 0x31525453
    head = struct.unpack_from('<6f', b, 4)
    p = 28
    groups = []
    for _ in range(2):
        n, i = struct.unpack_from('<2I', b, p); p += 8
        v = np.frombuffer(b, dtype=np.int16, count=n * 8, offset=p).reshape(n, 8); p += n * 16
        idx = np.frombuffer(b, dtype=np.uint32, count=i, offset=p); p += i * 4
        groups.append((v, idx))
    return head, groups, p, len(b)

if __name__ == '__main__':
    head, groups, end, size = read(sys.argv[1])
    print('offset radius frontRadius rear front tail =', [round(x, 4) for x in head], 'end', end, 'size', size)
    for name, (v, idx) in zip(['body', 'wheel'], groups):
        pos = v[:, :3] / 12000
        print(name, 'verts', len(v), 'tris', len(idx) // 3, 'min', pos.min(0).round(3), 'max', pos.max(0).round(3))
        codes, counts = np.unique(v[:, 6], return_counts=True)
        print('  finish codes', dict(zip(codes.tolist(), counts.tolist())))
        print('  occlusion byte range', v[:, 7].min(), v[:, 7].max())
        for c in codes:
            sel = pos[v[:, 6] == c]
            print(f'   code {c:2d} centre {((sel.min(0)+sel.max(0))/2).round(2)} size {(sel.max(0)-sel.min(0)).round(2)}')
