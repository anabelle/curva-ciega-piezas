# /// script
# dependencies = ["numpy","pillow"]
# ///
"""Recolourable Poly Haven scans. Keep planes separate during JPEG coding."""
from pathlib import Path
import sys
import json
import subprocess
from PIL import Image
import numpy as np

root=Path('temp/scans')
root.mkdir(exist_ok=True,parents=True)
names='blue_metal_plate linoleum_brown rubber_tiles weathered_pvc_tank brown_leather rough_linen leather_white dirty_carpet'.split()

def get(url,name):
    path=root/name
    if not path.exists():
        subprocess.run(['curl','-fsSL','--retry','2',url,'-o',str(path)],check=True)
    return path

def tile(name,size):
    get('https://polyhaven.com/a/'+name,name+'.html')
    manifest=json.loads(get('https://api.polyhaven.com/files/'+name,name+'.json').read_text())
    def plane(tag,mode):
        path=get(manifest[tag]['2k']['jpg']['url'],name+'_'+tag+'.jpg')
        im=Image.open(path).convert(mode).resize((size,size),Image.Resampling.LANCZOS)
        return np.asarray(im,dtype='f')
    # Preserve low contrast surfaces through quantisation. Colour is the
    # scanned luminance times the trim dye in the shader.
    def stretch(a):
        return np.clip(128+(a-a.mean())*min(5,39/max(1,a.std())),0,255).astype('u1')
    normal=plane('nor_gl','RGB')
    return [stretch(x) for x in (normal[:,:,0],normal[:,:,1],plane('Rough','L'),plane('Diffuse','L'))]

get('https://polyhaven.com/license','license.html')
prefix='beetle' if '--beetle' in sys.argv else 'r4'
for size,name in [(512,prefix+'-skins'),(256,prefix+'-small')]:
    path=Path('public/models')/(name+'.bin')
    planes=[np.hstack(tile(k,size)) for k in names]
    for layer in ("capture","padding"):
        cache=root/'beetle' if prefix=='beetle' else root
        maps = np.rint(np.load(cache/(layer+".npy"))*255).astype("u1")
        planes.append(np.hstack([np.asarray(Image.fromarray(a).resize(
            (size,size),Image.Resampling.LANCZOS)) for a in maps.transpose(2,0,1)]))
    Image.fromarray(np.vstack(planes)).save(path,'JPEG',quality=86 if size==512 else 83,optimize=True)
    print(path,path.stat().st_size)
