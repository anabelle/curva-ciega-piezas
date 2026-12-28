# /// script
# dependencies = ["numpy","embreex"]
# ///
"""Open single seater, millimetres in the sprung frame of body 27."""
import gzip
from math import pi, sin, cos
from struct import pack
from pathlib import Path
import numpy as np
from mesh import Mesh
from transport import trace

body, wheel = Mesh(), Mesh()
pivot = (0,.682,-.375,-.31)
carbon, paint, pad, tyre, alloy, grip, red, gold, blue, ink, screen, led = range(100,112)

def loft(mesh, material, sections, power=.6, sides=48):
    # Superellipse stations (z, centre height, half width, half height).
    t=np.linspace(0,2*pi,sides+1)
    def curve(x): return np.sign(x)*abs(x)**power
    mesh.grid(material,[[[w*x,y+h*v,z] for x,v in zip(curve(np.cos(t)),curve(np.sin(t)))]
                        for z,y,w,h in sections])

def face(mesh,m,w,h,z):
    mesh.grid(m,[[[x,y,z] for x in (-w,w)] for y in (-h,h)])

# Crown falls away to the nose. The raised shoulders curl back around
# the opening and meet a separate padded inner return.
loft(body,paint,[(-2540,235,46,32),(-2240,297,79,90),(-1880,410,137,152),
    (-1565,463,185,204),(-1180,466,201,220),(-830,465,235,235),
    (-709,460,248,232),(-650,452,252,224),(-608,444,243,212),
    (-592,432,225,200),(-591,432,1,1)],.53)
body.box(carbon,(0,344,-550),(477,532,110),36,6)
body.pipe(carbon,[(0,550,-562),(0,662,-420)],31,24)
# Raised composite scuttle and the radio whip ahead of the opening.
body.pipe(carbon,[(215*sin(t),698-24*sin(t)**2,-638+90*sin(t)**2)
                  for t in np.linspace(-pi/2,pi/2,48)],17,18)
body.pipe(carbon,[(0,672,-1260),(0,699,-1260),(0,708,-1260)],[17,13,7])
body.pipe(alloy,[(0,707,-1260),(0,716,-1260)],5)
body.pipe(carbon,[(0,716,-1260),(0,820,-1248)],[3,1.65])
for s in (-1,1):
    path=[]
    for t in np.linspace(0,1,40):
        x=s*(238-213*t**8+19*sin(t*pi))
        y=701-48*sin(pi*t)+42*(1-t)**6
        path.append((x,y,295-900*t))
    body.grid(carbon,[[[x+s*u,y+v,z] for u,v in
        [(-21,-580),(-24,-213),(-24,-40),(-19,-7),(0,0),(42,-6),(74,-55),(80,-550)]] for x,y,z in path])
    body.pipe(paint,path,29,20)
    body.pipe(pad,[(x-s*30,y-12,z) for x,y,z in path],np.linspace(42,24,len(path)),24)
    body.pipe(carbon,[(x-s*37,y+20,z) for x,y,z in path[:23]],2)
    body.pipe(carbon,[(s*227,601,-534),(s*254,635,-529),(s*307,658,-515),(s*397,698,-492)], [17,14,10,12])
    with body.frame((s*417,705,-462),1,-s*.42):
        loft(body,paint,[(-72,0,9,4),(-59,0,56,16),(-31,1,89,30),(-8,0,95,32),(0,0,94,31),(1,0,83,25)],.44)
        body.box(carbon,(0,0,-3),(174,54,11),5)
        face(body,25,81,22,2.6)
    # Wishbones, pushrod and steering link. Endpoints ride with the upright.
    with body.frame(role=21):
        for y,z,h,d in [(490,-1880,478,-1600),(520,-1130,478,-1530),
                        (220,-1840,253,-1590),(240,-1210,253,-1520),
                        (607,-1370,263,-1565),(398,-1240,394,-1440)]:
            body.pipe(carbon,[(s*161,y,z),(s*620,h,d)],[16,11],14)
            body.pipe(alloy,[(s*590,h,d),(s*636,h,d)],14)
    with body.frame((s*764.827,355.735,-1565.139),1,pi/2,role=20):
        # Rounded shoulder, sidewall bulge and dished hub. Axial section
        # runs from the inner bead around the slick to the outer bead.
        section=[(-151,195),(-156,213),(-161,264),(-161,307),(-156,331),
                 (-148,345),(-138,351),(-125,354),(-90,355),(0,355.735)]
        loft(body,tyre,[(s*z,0,r,r) for z,r in (section+[(-z,r) for z,r in section[-2::-1]])[::s]],1,96)
        for z,r in [(-162,256),(-162,290),(-155,329)]:
            loft(body,tyre,[(s*(z+i),0,r+i,r+i) for i in (-2,0,2)],1,72)
        loft(body,alloy,[(s*z,0,r,r) for z,r in [(-130,1),(-139,160),(-154,188),(-156,196),(-149,201)]],1,64)
        body.pipe(carbon,[(0,0,-s*162),(0,0,0)],177,48)
        body.pipe(alloy,[(0,0,-s*171),(0,0,-s*160)],56,24)

# Hand controller with separate bridged grips and sprung paddle blades.
loft(wheel,carbon,[(-39,0,6,5),(-38,0,71,59),(-30,0,89,78),
    (-19,0,93,81),(3,0,92,80),(8,0,88,77),(8,0,1,1)],.34,72)
for s in (-1,1):
    wheel.pipe(grip,[(x*s,y,z) for x,y,z in [(69,60,-4),(102,65,-3),(120,61,0),
        (129,50,1),(132,32,1),(133,12,0),(133,-9,0),(131,-34,1),
        (125,-53,2),(114,-62,1),(82,-59,-1),(61,-52,-2)]],
        [15,16,19,20,17,16,17,19,18,15,12,11],24)
    with wheel.frame(role=1 if s<0 else 2):
        wheel.pipe(alloy,[(0,0,-54),(s*110,0,-52)],7)
        wheel.box(carbon,(s*106,2,-51),(35,92,8),4)
    for i,m in enumerate([red,blue,gold,ink] if s<0 else [blue,gold,ink,red]):
        x,y=s*(77 if i else 86),58-i*26
        wheel.pipe(alloy,[(x,y,4),(x,y,11)],10,24)
        wheel.pipe(m,[(x,y,10),(x,y,16),(x,y,18)],[8,8,6],24)
    # Thumb roller, alternating exposed ridges and anodised grooves.
    with wheel.frame((s*75,-44,10),0,pi/2):
        wheel.pipe(alloy,[(0,0,-13),(0,0,13)],7,16)
        for j in range(-10,11,4):
            wheel.pipe(blue if s<0 else gold,[(0,0,j),(0,0,j+2)],8,16)
    for y in [-56,72]:
        wheel.pipe(alloy,[(s*65,y,6),(s*65,y,10)],3,12)
        wheel.pipe(carbon,[(s*65,y,10),(s*65,y,11)],1.7,6)
wheel.box(carbon,(0,-35,8),(131,66,5),2)
wheel.box(grip,(0,24,9),(128,77,10),5)
with wheel.frame((0,24,0)): face(wheel,screen,59,33,14.1)
for j in range(15):
    x=(j-7)*7.5
    wheel.pipe(led,[(x,69,7),(x,69,10),(x,69,11)],[3,3,2],12)
for x,m in zip([-46,0,46],[blue,gold,red]):
    y=-44 if x else -49
    wheel.pipe(alloy,[(x,y,6),(x,y,12)],17,32)
    wheel.pipe(m,[(x,y,11),(x,y,15)],15,32)
    wheel.pipe(carbon,[(x,y,14),(x,y,23)],12,24)
    for i in range(12):
        with wheel.frame((x,y,0),2,i*pi/6):
            wheel.box(ink,(0,19,11),(1.3,3,1))
            wheel.pipe(grip,[(0,11,15),(0,11,22)],1.6,6)
    for i in (0,3,6,9):
        with wheel.frame((x,y,0),2,i*pi/6):
            wheel.box(m,(0,20,11.7),(3,3,1))
    with wheel.frame((x,y,24),2,x*.018):
        wheel.box(m,(0,3,0),(7,20,5),2)
        wheel.box(ink,(0,9,3),(2,6,1))

data=b'CKP4'+pack('<4f',*pivot)+body.encode(eye=(0,910,80))+wheel.encode()+pack('<II',0,0)
data+=trace(body,wheel,pivot,open_car=True)[0]
Path('public/models/formula-cabin.bin').write_bytes(gzip.compress(data,mtime=0))
