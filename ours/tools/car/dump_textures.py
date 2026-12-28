import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from inspect_glb import load
src, out = sys.argv[1], sys.argv[2]
j, b = load(src)
print(j['materials'][0].get('pbrMetallicRoughness'), j['materials'][0].get('normalTexture'))
for i, im in enumerate(j.get('images', [])):
    v = j['bufferViews'][im['bufferView']]
    o = v.get('byteOffset', 0)
    data = b[o:o + v['byteLength']]
    ext = 'png' if data[:4] == b'\x89PNG' else 'jpg'
    open(f'{out}/tex{i}.{ext}', 'wb').write(data)
    print(i, im.get('name'), ext, len(data))
for k, n in enumerate(j['nodes']):
    print(k, n.get('name'), {x: n[x] for x in n if x in ('matrix', 'scale', 'translation', 'rotation')})
