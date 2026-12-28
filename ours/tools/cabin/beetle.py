# /// script
# dependencies = ["numpy","embreex","bpy==5.3.1","scipy"]
# requires-python = "==3.13.*"
# ///
"""Export 1300. Build in a fresh interpreter, then run skins.py --beetle."""
from math import sin, cos, pi
from pathlib import Path
from struct import pack
import gzip
import numpy as np
import sculpt
from sculpt import loft
from transport import trace
from r4 import (body, wheel, glass, box, pipe, frame, paint, vinyl, rubber,
                plastic, rim, lining, steel, black, bright, doors, floor,
                mirror, grip, wipers)

pivot = (-.29,.951,-.093,-.35)
angles = np.linspace(0,2*pi,65)

def shell():
    # Flat glass with a rising lower edge. Keep UVs in the wipe plane.
    with glass.frame((0,1058,-628),0,.50):
        glass.grid(26,[[[x,y,0] for x in np.linspace(-547.5,547.5,21)]
                       for y in np.linspace(0,380,13)])
    with frame((0,1058,-628),0,.50):
        wipers(1058,-628)
        outline=[]
        for i,(x,y) in enumerate([(432,245),(-432,245),(-462,26),(462,26)]):
            r=58 if i<2 else 39
            for a in np.linspace(i*pi/2,(i+1)*pi/2,11):
                outline.append((x+r*cos(a),y+r*sin(a)))
            if i in (0,2):
                outline.extend((u,y+(r if i==0 else -r)) for u in np.linspace(x,-x,24)[1:-1])
        def border(t):
            return [(x*t,150+(y-150)*t+17-51*(x/500)**2,0) for x,y in outline]
        for m,k,r,z in [(paint,1.104,26,0),(rubber,1,13,6),(bright,1.002,2,19)]:
            loop=[(x,y,z) for x,y,_ in border(k)]
            pipe(m,loop+[loop[0]],r,10,False)
        for s in (-1,1):
            pipe(paint,[(s*550,-86,58),(s*545,156,58),(s*509,315,57)],47)
    xs=np.linspace(-1,1,33)
    loft(body,lining,[[(552*u,y-41*u**4,z) for y,z in
         [(1337,-511),(1342,-442),(1379,-310),(1432,-305),(1443,-532)]] for u in xs])
    body.grid(lining,[[[565*u,1463-90*u**4-74*((z-235)/750)**2,z]
                       for u in xs] for z in range(-429,1320,100)],(0,-1,0))
    pipe(bright,[(0,1390,-369),(0,1348,-362),(0,1312,-329)],6)
    mirror(0,1301,-315,190,54,.22,24)
    # STR1 crown samples, rolled edges and raised centre moulding.
    stations=[(-613,1073,537),(-713,1068,510),(-890,1058,462),(-1100,1036,397),
              (-1300,1000,357),(-1500,944,317),(-1600,880,300),(-1800,684,274)]
    body.grid(18,[[[u*w,h-120*u*u-37*u**8,z] for u in xs] for z,h,w in stations],(0,1,0))
    pipe(bright,[(0,h,z) for z,h,w in stations],5)
    for s in (-1,1):
        body.grid(18,[[[s*(x+w*u),h-182*u*u,z] for u in xs] for z,h,x,w in
            [(-630,1018,515,170),(-850,950,519,201),(-1110,917,530,225),
             (-1310,875,542,209),(-1500,799,553,167),(-1730,681,550,139)]],(0,1,0))
        pipe(bright,[(s*543,839,-1350),(s*543,845,-1410),(s*543,824,-1455)],[5,32,30],16)

def steering():
    grip()
    for s in (-1,1):
        loft(wheel,rim,[[(s*x,9*x/180+h*sin(a),z+10*cos(a))
              for a in angles[:-1:6]] for x,h,z in
              [(0,23,-14),(40,20,-13),(69,16,-12),(143,13,-6),(166,16,-5),(179,27,-4)]])
        wheel.pipe(bright,[(s*25,0,8),(s*104,5,11),(s*120,6,9)],4,12)
    wheel.pipe(bright,[(120*cos(a),6-120*sin(a),9+8*sin(a))
                        for a in angles[:33]],2.6,10)
    for m,levels in [(rim,[(-87,21),(-48,32),(-12,42),(8,41)]),
                     (bright,[(7,42),(13,42),(16,38)]),(plastic,[(15,36),(20,35),(24,28),(26,6)])]:
        wheel.pipe(m,[(0,0,z) for z,r in levels],[r for z,r in levels],40)
    wheel.pipe(bright,[(29*cos(a),29*sin(a),24) for a in angles],1.2,6,False)
    with frame((-290,951,-93),0,pivot[3]):
        pipe(black,[(0,0,-455),(0,0,-60)],19)
        pipe(plastic,[(0,0,-163),(0,0,-155),(0,0,-85)],[27,37,32],24)
        pipe(bright,[(-23,0,-119),(-125,38,-91)],5)
        pipe(rim,[(-110,34,-96),(-150,48,-84),(-158,51,-82)],[8,12,7],16)

def lever():
    pipe(rubber,[(0,y,-236) for y in (352,366,374,382,395,403,422)],
         [61,62,42,49,31,35,13],24)
    with frame(role=14):
        pipe(bright,[(0,362,-236),(0,489,-236),(0,599,-236)],7,12)
        pipe(rim,[(0,599+26*sin(a),-236) for a in np.linspace(-1.53,1.53,14)],
             [26*cos(a) for a in np.linspace(-1.53,1.53,14)],24)
    pipe(steel,[(0,349,221),(0,409,159),(0,449,-48)],[23,15,11])
    pipe(rim,[(0,428,61),(0,449,-48)],16)
    pipe(bright,[(0,449,-48),(0,451,-60)],7)

def dial():
    # Atlas scale 4 pixels/mm. Only the circle inside the metal ferrule
    # carries ink. The other half of the atlas is the remote fuel window.
    def disc(mesh,m,layers):
        rows=[[(r*cos(a),r*sin(a),z) for a in angles] for r,z in layers]
        mesh.grid(m,rows,uv=[[(.25+x/256,.5+y/128) for x,y,z in row] for row in rows])
    disc(body,89,[(56,6),(.01,6)])
    disc(body,94,[(59,0),(56,4),(56,13),(54,15)])
    disc(body,bright,[(54,15),(55,18),(57,19),(61,17),(63,14),(64,0)])
    disc(glass,95,[(55,15),(40,17),(23,18),(.01,18.5)])
    with frame(role=16):
        body.grid(96,[[[x,v*r,10-abs(v)*.5] for x,r in
                        [(-7,1.3),(0,2),(41,1),(51,.28)]] for v in (-1,0,1)])
    pipe(94,[(0,0,10),(0,0,13),(0,0,15)],[8,7,4],24)
    for x,y in [(-11,-30),(0,-33),(11,-30),(0,20)]:
        rows=[[(x+r*cos(a),y+r*sin(a),z) for a in angles[::4]]
              for r,z in [(4,6.2),(3,7),(.01,7.6)]]
        body.grid(93,rows,uv=[[(.25+u/256,.75+v/256) for u,v,z in row] for row in rows])
    box(bright,(105,0,7),(65,59,15),7)
    box(94,(105,0,14),(57,52,6),3)
    body.grid(89,[[[105+i*26,j*22,17.5] for i in (-1,1)] for j in (-1,1)],
              uv=[[(.75+i*26/256,.5+j*22/128) for i in (-1,1)] for j in (-1,1)])
    glass.grid(95,[[[105+i*26,j*22,19] for i in (-1,1)] for j in (-1,1)])

def dash():
    loft(body,paint,[[(u*613,y-40*u**4,z-57*u*u) for y,z in
          [(778,-621),(1063,-663),(1070,-600),(1057,-476),(1048,-433),
           (1030,-409),(1000,-402),(878,-383),(836,-371),(821,-380),
           (820,-411),(809,-430),(782,-433)]] for u in np.linspace(-1,1,35)],crease=(8,10))
    for s in (-1,1):
        pipe(black,[(s*x,1066-40*(x/613)**4,-551) for x in range(122,456,24)],7)
        box(black,(s*306,594,-618),(615,523,55))
    # A raised reveal follows the two banks of vertical slots.
    with frame((-290,948,-387),0,-.19):
        for s in (-1,1):
            for k in (-1,1):
                path=[(s*x,k*y,4-(s*x-290)**2*.00014)
                      for x,y in [(64,59),(115,60),(177,60),(188,58),(194,51),(195,0)]]
                pipe(paint,path,4,8)
    with frame((-290,948,-387),0,-.19), glass.frame((-290,948,-387),0,-.19):
        dial()
        for s in (-1,1):
            for j in range(20):
                x=67+j*6
                y=max(6,64**2-x*x)**.5
                z=5-(s*x-290)**2*.000145
                for k in (-1,1):
                    pipe(black,[(x*s,k*max(y,8),z),(x*s,k*(56-6*(j/19)**6),z)],1.85,6)
            pipe(bright,[(s*x,-6,8-(s*x-290)**2*.00012) for x in (61,99,153,210)],3)
        for x,y in [(201,35),(362,35),(195,-80),(352,-80)]:
            pipe(bright,[(x,y,-16),(x,y,27)],6)
            pipe(lining,[(x,y,21),(x,y,33),(x,y,36)],[10,14,12],16)
        box(bright,(292,-9,7),(191,50,20),8)
        box(94,(292,-7,16),(134,32,7),3)
        for j in range(33):
            box(lining,(231+j*3.8,-4,20),(1,9 if j%4 else 16,1))
        for x in (215,369):
            pipe(rim,[(x,-9,15),(x,-9,37)],15,20)
        for j in range(5):
            box(black,(244+j*24,-28,25),(21,11,21),3)
    with frame((309,938,-405),0,-.16):
        box(rubber,(0,0,-3),(361,149,17),8)
        loft(body,paint,[[(u*179,y-5*u**8*np.sign(y),z-2*u*u) for y,z in
            [(-73,-8),(-73,12),(-71,16),(-61,18),(1,19),(61,18),(71,16),(73,12),(73,-8)]]
            for u in np.r_[-1,-.998,np.linspace(-.985,.985,21),.998,1]])
        pipe(bright,[(-177,0,18),(0,0,20),(177,0,18)],3)
        pipe(bright,[(0,0,15),(0,0,29)],12,20)
        box(black,(0,0,30),(3,13,1))
        pipe(rim,[(-159,91,-45),(-148,90,31),(-117,90,49),(119,90,49),
                  (147,90,26),(155,90,-53)],12)

if __name__=='__main__':
    shell()
    doors()
    for s in (-1,1):
        with frame((s*590,945,0),2,s*.139):
            pipe(bright,[(-48*s,-151,-315),(-73*s,-151,-315)],21,20)
            pipe(bright,[(-75*s,-151,-315),(-87*s,-205,-249)],8)
            pipe(rim,[(-83*s,-205,-249),(-113*s,-205,-249)],14,16)
            for y in range(-207,-407,-34):
                pipe(vinyl,[(-54*s,y,z) for z in (-416,-215,-36,126,266)],2.1,6)
    floor()
    steering()
    lever()
    dash()
    print('Dense',sculpt.dense_count,flush=True)
    data=b'CKP4'+pack('<4f',*pivot)
    data+=body.encode(eye=(-290,1230,283))+wheel.encode(eye=(0,120,470))+glass.encode(False)
    transfer,views=trace(body,wheel,pivot)
    cache=Path('temp/scans/beetle')
    cache.mkdir(parents=True,exist_ok=True)
    np.save(cache/'capture',views)
    np.save(cache/'padding',np.vstack([sculpt.seat_maps[k] for k in (False,True)]))
    Path('public/models/beetle-cabin.bin').write_bytes(gzip.compress(data+transfer,mtime=0))
