# /// script
# dependencies = ["numpy","embreex","bpy==5.3.1","scipy"]
# requires-python = "==3.13.*"
# ///
"""1985 GTL. All shapes built here, including the bonnet."""
from math import sin,cos,pi
from pathlib import Path
from struct import pack
import gzip
import numpy as np
from mesh import Mesh
import sculpt
from sculpt import loft
from transport import trace

body, wheel, glass = Mesh(), Mesh(), Mesh()
box, pipe, frame = body.box, body.pipe, body.frame
paint, vinyl, rubber, plastic, rim, cloth, lining, mat = range(81,89)
steel, black, bright = 64, 17, 79
pivot = (-.275,.899,-.088,-.43)

def card(mesh,m,x,y,z,w,h):
    mesh.grid(m,[[[x+i*w/2,y+j*h/2,z] for i in (-1,1)] for j in (-1,1)])

def wipers(base,depth):
    for k,x in enumerate((-487,36)):
        pipe(steel,[(x,2,-22),(x,2,0)],10)
        for m,c,d in [(40,(118,1,-12),(230,7,5)),(42,(275,0,-3),(338,6,5)),
                      (40,(275,0,-7),(300,4,4)),(40,(235,0,-10),(35,10,9))]:
            start = len(body.verts)
            a = .072
            with frame((x,3,0),2,a):
                box(m+k,c,d)
            for v in body.verts[start:]:
                u,y = v[0]-x,(v[1]-base)*cos(.5)+(v[2]-depth)*sin(.5)-3
                v[7:9] = [(u*cos(a)+y*sin(a))*.001,(y*cos(a)-u*sin(a))*.001]

def screen():
    # 1095 x 380 flat glass. Develop wipers in its plane.
    for mesh in (body,glass):
        with mesh.frame((0,985,-572),0,.50):
            if mesh is glass:
                mesh.grid(26,[[[x,y,0] for x in np.linspace(-547.5,547.5,21)] for y in np.linspace(0,380,13)])
                continue
            for s in (-1,1):
                for x,w,z,m in [(556,45,3,paint),(537,24,6,rubber),(534,4,17,plastic)]:
                    box(m,(s*x,190,z),(w,401,22 if z<10 else 4),5)
            for y in (0,380):
                box(rubber,(0,y,4),(1080,25,23),9)
                box(plastic,(0,y,15),(1080,4,4),1)
            wipers(985,-572)
    # Cowl and pressed longitudinal stiffening beads.
    box(paint,(0,944,-572),(1170,105,135),9)
    box(rubber,(0,964,-633),(1080,15,35),5)
    xs = np.array([-1,-.97,-.91,-.82,-.66,-.63,-.61,-.57,-.55,-.4,-.2,0,
                   .2,.4,.55,.57,.61,.63,.66,.82,.91,.97,1])
    def hood(u,z,h):
        v = abs(u)
        return [u*570,h-21*v*v-95*max(0,v-.91)*6 + 6*(.57<=v<=.61),z]
    body.grid(18,[[hood(u,z,h) for u in xs] for z,h in
                  [(-552,959),(-652,949),(-735,944),(-930,927),(-1200,891),(-1450,853),(-1630,827),(-1710,788)]])
    box(black,(0,950,-690),(579,7,60),3)
    for x in range(-277,278,12):
        box(plastic,(x,954,-690),(4,5,57))
    # Bowed headlining and the narrow binding over each door.
    xs = np.linspace(-1,1,21)
    body.grid(lining,[[[567*u,1389+84*(1-u**4)-30*max(0,-z/320)**2,z]
                       for u in xs] for z in (-383,-302,-206,0,205,541,700,1050,1450,1850)],(0,-1,0))
    loft(body,lining,[[(550*u,y-25*u**4,z+15*u*u) for y,z in
                         [(1368,-393),(1357,-369),(1362,-330),(1394,-302),
                          (1446,-305),(1469,-366),(1444,-407)]]
                         for u in np.linspace(-1,1,17)])
    for z in (82,622,1117):
        pipe(lining,[(567*u,1389+84*(1-u**4)-2,z+11*u*u) for u in xs],3.2,8)
    for s in (-1,1):
        pipe(lining,[(s*509,1407,-329),(s*521,1422,26),(s*521,1422,658)],17,12)
    loft(body,paint,[[(558*u,y-12*u**8,z+5*u*u) for y,z in
                       [(1320,-389),(1319,-373),(1326,-341),(1341,-324),
                        (1376,-319),(1389,-398),(1339,-412)]]
                       for u in np.linspace(-1,1,15)],crease=(2,4))
    for s in (-1,1):
        # Radiused rubber corners, a shallow pressed channel around the frame.
        with frame((0,985,-572),0,.5):
            for y,k in ((46,-1),(334,1)):
                arc = [(s*(488+41*cos(t)),y+k*41*sin(t),9) for t in np.linspace(0,pi/2,9)]
                pipe(rubber,arc,10,8)
            pipe(paint,[(562*s,-4,17),(562*s,382,17)],6)
        loft(body,lining,[[(s*(289+206*u),y+8*u**8,z-6*u*u) for y,z in
                            [(1320,-305),(1320,-292),(1326,-289),(1392,-290),
                             (1408,-294),(1406,-312),(1326,-311)]]
                             for u in (-1,-.98,-.89,-.65,0,.75,.94,.99,1)])
        pipe(lining,[(s*105,1323,-296),(s*462,1323,-296)],2.3)
        box(plastic,(s*453,1390,-292),(41,20,11),4)
        pipe(steel,[(s*452,1390,-289),(s*452,1390,-285)],4)
        pipe(steel,[(s*458,1389,-355),(s*458,1389,-289),(s*407,1389,-289)],5)
    pipe(black,[(0,1383,-322),(0,1349,-289),(0,1300,-286)],8)
    mirror(0,1298,-270,186,64,.23,24)

def mirror(x,y,z,w,h,yaw,m):
    with frame((x,y,z),1,yaw):
        box(rubber,(0,0,-11),(w+14,h+14,23),11)
        box(plastic,(0,0,-3),(w+7,h+7,8),4)
        # Rounded glass inside a raised return.
        rows,uv = [],[]
        for v in (-1,-.95,-.84,.84,.95,1):
            y = v*h/2
            x = w/2-max(0,abs(v)-.84)**2*193
            rows.append([(-x,y,1.3),(x,y,1.3)])
            uv.append([(0,.5+v/2),(1,.5+v/2)])
        body.grid(m,rows,(0,0,1),uv)

def door(s):
    # Across the waist, from the outer flange over the weatherstrip bed
    # and into the inner pressing. The steel draws in around both corners.
    levels = [(20,-655),(29,-41),(21,-12),(11,-5),(-12,-4),(-26,-7),
              (-37,-18),(-39,-46),(-35,-84),(-29,-119),(-29,-537),
              (-33,-580),(-29,-636),(-11,-658)]
    zs = [-535,-529,-501,-454,-327,-160,0,137,284,329,346,351]
    loft(body,paint,[[(s*(x-5*(1-u*u)),y-12*u**12,z) for x,y in levels]
                     for z in zs for u in [(z+92)/443]],crease=(3,8,12))
    # Card tucked inside the rolled flange, rounded corners and welded ribs.
    seam = [(-32,-91),(-44,-88),(-49,-94),(-50,-144),(-47,-181),(-49,-188),
            (-52,-195),(-52,-289),(-52,-409),(-48,-416),(-47,-422),
            (-50,-431),(-51,-517),(-48,-595),(-39,-600),(-26,-596)]
    def cardpoint(x,y,z):
        t=abs((z+69)/425)
        return s*(x+13*t**14),y+(-1 if y>-300 else 1)*41*t**12,z
    loft(body,vinyl,[[cardpoint(x,y,z) for x,y in seam] for z in
                     (-494,-489,-468,-422,-335,-174,0,149,254,293,322,331)],crease=(5,9))
    for y in (-188,-421):
        pipe(vinyl,[cardpoint(-50,y,z) for z in np.linspace(-477,324,17)],2.2,6)
    body.grid(cloth,[[cardpoint(-53.2,y,z) for z in np.linspace(-469,316,17)]
                     for y in np.linspace(-411,-193,6)],(-s,0,0))
    for z in (-447,296):
        for y in (-121,-558):
            pipe(steel,[(-48*s,y,z),(-51*s,y,z),(-52*s,y,z)],[4.7,4.6,3.8],10)
            box(black,(-52*s,y,z),(1,1,6))
    for x,r in [(-14,5),(11,6)]:
        pipe(rubber,[(s*x,-u**12*6,z) for z in zs for u in [(z+92)/443]],r,8)
    pipe(66,[(-20*s,-2,-496),(-20*s,0,312)],2.8,8)
    for y,k in [(51,-1),(348,1)]:
        for z,side in [(-437 if k<0 else -313,-1),(262,1)]:
            pipe(rubber,[(-14*s,y+k*48*sin(a),z+side*47*cos(a)) for a in np.linspace(0,pi/2,9)],8,8)
    for z in (-118,303):
        pipe(rubber,[(0,y,z+(-105 if z<0 else 0)*(y/422)**2) for y in range(0,429,42)],7.1,8)
        pipe(steel,[(-6*s,y,z+(-105 if z<0 else 0)*(y/422)**2) for y in range(0,429,42)],2.4,6)
    # Fingertip recess and the spring latch on the sliding pane.
    def capsule(x,y,z,r,length):
        return [(s*x,y+r*sin(a),z+k*length+r*cos(a))
                for k in (1,-1) for a in np.linspace(-k*pi/2,pi-k*pi/2,9)]
    # Each semicircle runs from bottom to top, then top to bottom.
    rows=[capsule(x,-42,-330,r,39) for x,r in [(-43,18),(-46,16),(-46,14),(-44,12)]]
    body.grid(paint,[row+[row[0]] for row in rows])
    body.grid(black,[rows[-1]+[rows[-1][0]],[(-44*s,-42,-330)]*19],(-s,0,0))
    latch=[(-4,-17),(-2,15),(-10,19),(-26,19),(-32,12),(-32,-6),(-28,-16)]
    loft(body,paint,[[(s*x,y+19,z) for x,y in latch] for z in (-164,-162,-157,-138,-134,-132)])
    pipe(steel,[(-29*s,23,-149),(-34*s,23,-149),(-37*s,23,-149)],[11,9,8],12)
    box(black,(-37*s,24,-149),(2,2,11))
    pipe(rubber,[(-47*s,-148,-130),(-86*s,-148,-112),(-86*s,-148,31),(-46*s,-148,49)],11)
    for y in (-158,-519):
        pipe(steel,[(-29*s,y-24,-514),(-29*s,y+24,-514)],8)
        pipe(66,[(-29*s,y-27,-514),(-29*s,y+27,-514)],4)
    for z in (-488,-429,262,305):
        pipe(paint,[(-37*s,-68,z),(-39*s,-68,z)],4,8)
    box(mat,(-55*s,-364,-494),(63,28,6),2)
    box(steel,(-42*s,-365,-486),(24,39,7),3)
    # A and B post flanges, rubber weather seal, roof channel and gutter.
    rail=[(-18,-36),(11,-34),(24,-18),(21,18),(13,30),(-15,34),(-28,23),(-29,-14)]
    for front in (True,False):
        def post(y,x,z):
            u=(y-202)/220
            return s*(x-6*u*u),y,(-527+161*y/420 if front else 401)+z*(1+.34*u**6)
        ys=[-19,-9,16,46,119,213,324,376,404,432]
        loft(body,paint,[[post(y,x,z) for x,z in rail] for y in ys],crease=(2,5))
        for x,z,r in [(-18,34,9),(-26,32,3),(-25,-26,4)]:
            pipe(rubber,[post(y,x,z*(1 if front else -1)) for y in ys],r,7)
    edge=[(-47,431),(-39,409),(-27,403),(-9,406),(18,412),(31,432),
          (32,447),(12,453),(-22,453),(-43,444)]
    loft(body,paint,[[(s*x,y+7*(1-(z/680)**2),z) for x,y in edge]
                     for z in (-388,-372,-331,-249,-95,106,301,457,658,690)],crease=(2,6))
    pipe(steel,[(s*33,444,z) for z in (-343,-220,110,352,634)],3)
    pipe(rubber,[(-18*s,405,z) for z in (-353,-300,-131,27,183,317,390)],7)
    box(paint,(0,-333,520),(59,663,337),12)
    box(vinyl,(-36*s,-333,522),(19,536,314),skip=(-2,3))

def doors():
    for s in (-1,1):
        with frame((s*590,945,0),2,s*.139):
            door(s)
            with glass.frame((s*590,945,0),2,s*.139):
                glass.grid(27,[[[0,0,-513],[0,0,314]],[[0,430,-342],[0,430,314]]])
        with frame(role=9 if s<0 else 10):
            pipe(black,[(568*s,921,-468),(663*s,935,-481),(705*s,984,-513)],10)
            mirror(704*s,1015,-480,129,93,-s*.39,25)
        pipe(lining,[(s*534,1412,z) for z in (-351,-275,42,356,676)],19)
        # Shoulder anchor, return strap and tongue.
        with frame((s*590,945,0),2,s*.139):
            box(plastic,(-41*s,253,425),(21,73,60),9)
            pipe(steel,[(-49*s,268,425),(-58*s,268,425)],10,6)
            box(mat,(-48*s,-103,425),(7,682,46),2)
            box(black,(-58*s,208,425),(27,21,58),6)
            box(steel,(-56*s,-38,425),(9,52,50),3)
            box(black,(-61*s,-42,425),(11,34,38),4)
        box(rubber,(s*33,533,241),(36,99,51),10)
        box(28,(s*33,584,241),(27,8,31),3)
        with frame((s*282,489,132),0,.066):
            cushion(False)
        with frame((s*282,763,393),0,.344):
            cushion(True)

def fascia():
    # A continuous folded section from the demister down the back of
    # the cubby, across the shelf and up into the padded retaining lip.
    section = [(965,-561),(969,-516),(970,-465),(970,-425),(967,-413),
               (959,-409),(917,-413),(873,-418),(839,-414),(828,-405),
               (826,-354),(827,-329),(830,-322),(851,-321),(855,-308),
               (854,-291),(848,-284),(828,-282),(806,-285),(802,-293),
               (801,-321),(803,-402),(804,-481),(813,-532),(914,-558)]
    stations = [-575,-569,-545,-524,-506,-482,-445,-436,-430,-424,-361,-297,-217,-147,
                -106,-99,-94,-89,-83,-42,2,58,87,104,146,203,254,282,313,374,446,495,513,533,564,575]
    def cross(x,i,y,z):
        end = np.clip((abs(x)-501)/43,0,1)
        pillar = np.clip((x-13)/39,0,1)*np.clip((278-x)/36,0,1)
        drop = 3.8*sin((x+426)*pi/448)**2
        if 4<=i<=9:
            z += max(76*end,52*pillar)
        if 11<=i<=20:
            if -430<=x<=-99:
                z -= 128
                y -= 46
            z -= 14*end+6*(x/570)**2
            y -= drop
        if i<6:
            y -= 9*end+drop*.53
        return x,y,z
    loft(body,vinyl,[[cross(x,i,*yz) for i,yz in enumerate(section)] for x in stations],
         crease=(4,9,14,19),detail=4)
    for lo,hi in ((-559,-438),(-88,555)):
        pipe(vinyl,[cross(x,15,854,-291) for x in np.linspace(lo,hi,29)],1.4,7)
    # A sprung bin, tilted slightly in its rebate.
    with frame((143,925,-351),2,-.012):
        box(black,(0,1,-5),(155,73,17),6)
        edge=[(31,-14),(34,-6),(34,10),(32,15),(24,17),(-29,17),(-33,13),(-33,-12)]
        loft(body,vinyl,[[(x,y-1.9*(x/75)**2,z-2*(x/75)**4) for y,z in edge]
                         for x in (-76,-74,-68,-40,0,40,68,74,76)],crease=(3,6))
        pipe(plastic,[(x,-34,11-.0004*x*x) for x in (-65,-42,0,42,65)],1.5,6)

def carrier():
    # Deep drawn hood widens at its base and tapers back to the cowl.
    rows=[]
    for z,h,b,l,r in [(-147,64,-84,-127,174),(-109,75,-91,-134,184),
                       (-48,83,-96,-138,191),(-13,84,-96,-140,192),
                       (-3,84,-95,-140,192),(2,81,-93,-137,189),(3,76,-89,-132,185)]:
        rows.append([(x,y,z) for x,y in [(l+13,h),(l+53,h+1),(22,h+2),(r-28,h),
            (r-6,h),(r,h-7),(r+2,9),(r+2,b+8),(r-4,b),(30,b-1),
            (l+7,b),(l-1,b+7),(l-1,8),(l,h-11),(l+3,h-4)]])
    loft(body,plastic,rows,crease=(4,8,10,14),detail=4)

def tray():
    edge=[(551,-567),(566,-567),(570,-510),(572,-409),(577,-351),
          (607,-345),(611,-338),(610,-325),(602,-323),(551,-327),(544,-342),(544,-467)]
    loft(body,plastic,[[(x,y-8*(1-u*u)+(42*u**12 if i in (2,3,4) else 0),
                         z-23*u**8) for i,(y,z) in enumerate(edge)]
                       for u in np.linspace(-1,1,15) for x in [342+208*u]],crease=(4,6,9))
def cluster():
    # Swept radiused aperture. The inner rebate holds a separate thermoformed sheet.
    def loop(w,h,r,z):
        return [(sx*(w-r)+r*cos(a),sy*(h-r)+r*sin(a),z)
                for k,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])
                for a in np.linspace(k*pi/2,(k+1)*pi/2,9)]
    def surround(m,layers):
        rows=[loop(*layer) for layer in layers]
        body.grid(m,[row+[row[0]] for row in rows])
    surround(94,[(108,55,7,7),(110,57,8,20),(110,57,8,25),(111,58,9,27),(113,60,10,28)])
    surround(84,[(113,60,10,28),(114,61,10,29),(120,68,11,29),(123,71,12,28),
                 (125,73,13,25),(126,74,14,21),(126,74,14,0)])
    surround(94,[(126,74,14,14),(126.5,74.5,14,13),(126,74,14,12)])
    card(body,89,0,0,7.3,218,110)
    # Stepped lip on the speedometer well.
    pipe(94,[(-57.48+46.4*cos(a),46.4*sin(a),7.67)
             for a in np.linspace(0,2*pi,81)],.58,6,False)
    # The lens is attached to the glazing draw and never casts an opaque shadow.
    with glass.frame((-289,887,-348),0,-.19):
        glass.grid(95,[[[111*u,58*v,20+3.5*(1-u*u)+1.4*(1-v*v)]
                        for u in np.linspace(-1,1,33)] for v in np.linspace(-1,1,15)])
    # Tapered blade on the spindle, at rest along +X. The vertex shader
    # rotates the same vertices in both the colour and depth passes.
    x=-270*218/1024
    with frame((x,0,0)):
        pipe(94,[(0,0,z) for z in (8,11,12,12.6,13)],[6,6,5.7,4,1],32)
        with frame(role=16):
            body.grid(96,[[[u,v*r,14-abs(v)*.65] for u,r in
                            [(-10,1.32),(0,1.52),(29,1.01),(32,.23)]] for v in [-1,-.5,.66,1]])
        for side in (-1,1):
            pipe(steel,[(side*15,0,7.4),(side*15,0,7.9)],1.5,14)
            box(black,(side*15,0,8),(2.6,.38,.22))
    for i in range(14):
        j=i+1 if i<3 else (i-3)%4 if i<11 else i-10
        px,py=597+94*j,110+99*((i+1)//4)
        x,y=(px-512)*218/1024,(256-py)*110/512
        angles=np.linspace(0,2*pi,25)
        pipe(94,[(x,y,7.4),(x,y,8.5),(x,y,9)],[8.7,8.6,8],24,False)
        layers=[(7.65,8.3),(7.3,9.7),(6.3,10.2),(3.6,10.6),(.001,10.7)]
        rows=[[(x+r*cos(a),y+r*sin(a),z) for a in angles] for r,z in layers]
        body.grid(93,rows,uv=[[(.5+u/218,.75+v/220) for u,v,z in row] for row in rows])

def dash():
    box(mat,(0,562,-603),(1170,777,56),8)
    fascia()
    for x in (-263,263):
        box(black,(x,969,-508),(348,5,25),2)
        for z in (-520,-496):
            box(vinyl,(x,973,z),(361,10,8),4)
        for i in range(-160,161,20):
            box(plastic,(x+i,970,-508),(3,5,22))

    # Recessed instrument carrier and four rocker switches
    with frame((-289,887,-348),0,-.19):
        carrier()
        box(black,(0,0,1),(230,118,12),5,3)
        cluster()
        box(black,(162,0,3),(48,145,14),6)
        for i in range(4):
            with frame((162,51-i*34,13),0,-.155):
                box(plastic,(0,0,0),(39,32,24),5)
                if i<2:
                    card(body,90+i,0,0,12.3,21,21)
        for x in (-104,104):
            pipe(black,[(x,-65,28),(x,-65,30)],3.7)
            box(steel,(x,-65,30),(4,1,1))
    # Column shroud, switch stalks, heater and lower parcel tray
    pipe(black,[(-275,611,-526),(-275,850,-192)],32,20)
    with frame((-275,823,-216),0,pivot[3]):
        box(plastic,(0,0,0),(144,66,84),17)
        for s in (-1,1):
            pipe(black,[(64*s,-13,0),(139*s,-13,6),(185*s,-13,36)],6)
            pipe(plastic,[(137*s,-13,5),(147*s,-13,12),(183*s,-13,35),(186*s,-13,37)],[9,13,13,10],16)
            pipe(steel,[(178*s,-13,32),(180*s,-13,33)],13.3,16)
    # Knurled choke and two recessed heater sliders.
    pipe(steel,[(-84,755,-452),(-84,755,-343)],8)
    pipe(rubber,[(-84,755,-344),(-84,755,-331)],16,20)
    for x in (-64,64):
        box(plastic,(x,700,-414),(90,31,21),4)
        box(black,(x,700,-402),(78,9,5))
        box(rubber,(x-13,700,-386),(14,15,32),4)
        box(steel,(x-13,700,-369),(2,9,2))
    box(black,(0,617,-494),(243,409,144),15)
    box(plastic,(0,584,-397),(243,144,65),10)
    for i in range(10):
        box(black,(0,535+i*11,-360),(211,5,10))
    pipe(black,[(-104,657,-473),(-104,657,-356)],11)
    box(plastic,(-104,657,-344),(31,24,26),7)
    with frame((0,-64,-15)):
        tray()
    pipe(mat,[(-492,659,-479),(-392,652,-498),(-101,646,-476)],6)
    pipe(black,[(-385,656,-478),(-367,591,-474),(-299,574,-537)],4)
    # Slotted retaining bosses in the forward bulkhead.
    for x in (-451,-201,182,457):
        pipe(steel,[(x,450,-578),(x,450,-571)],8,8)
        box(black,(x,450,-570),(10,1.5,1))
    # Return of the driver's parcel pocket.
    loft(body,mat,[[(x,y-.00013*(x+310)**2,z) for y,z in
                    [(625,-493),(626,-357),(637,-351),(638,-342),
                     (622,-336),(614,-346),(615,-493)]]
                    for x in (-508,-497,-451,-338,-263,-162,-131,-124)])


def gear():
    pipe(black,[(0,770,-490),(0,770,-367)],24)
    for z,r in ((-369,26),(-360,23),(-352,18)):
        pipe(rubber,[(0,770,z-4),(0,770,z),(0,770,z+4)],[r-3,r,r-3],20)
    with frame(role=15):
        curve = [(0,860-90*cos(a),-223+90*sin(a)) for a in np.linspace(0,pi/2,13)]
        path = np.asarray([(0,770,-496),(0,770,-485),*curve,(0,873,-133),(0,875,-133)])
        dirs = np.gradient(path,axis=0)
        dirs /= np.linalg.norm(dirs,axis=1,keepdims=True)
        loft(body,bright,[[p+7.4*np.array([cos(a),sin(a)*dz,-sin(a)*dy])
                           for a in np.linspace(0,2*pi,12,endpoint=False)]
                          for p,(_,dy,dz) in zip(path,dirs)])
        loft(body,rim,[[(r*cos(a),y,-133+r*sin(a)) for a in np.linspace(0,2*pi,17,endpoint=False)]
                       for y,r in [(858,10),(859,12),(899,14),(926,21),(934,22),
                                   (942,18),(947,12),(947,9)]])
        with frame((0,947.3,-133),0,-pi/2):
            card(body,92,0,0,0,14,14)

def floor():
    for s in (-1,1):
        box(mat,(s*558,535,-558),(99,571,133),11)
        box(mat,(s*552,418,-171),(48,316,666))
    box(mat,(0,251,-73),(1181,63,1106),8)
    box(rubber,(0,306,-96),(218,116,904),36)
    for s in (-1,1):
        box(black,(s*317,286,-272),(394,9,547))
        for x in range(-174,176,14):
            box(rubber,(s*317+x,293,-272),(7,6,489))
    for i,x in enumerate((-184,-291,-409)):
        w,h = (43,97) if not i else (68,58)
        with frame(role=11+i):
            pipe(black,[(x,585,-535),(x,385,-457)],8)
            with frame((x,385,-457),0,-.43):
                box(rubber,(0,0,0),(w,h,19),6)
                for u in range(-1-i%2,2+i%2):
                    box(plastic,(u*11,0,10),(5,h-9,3))

def grip():
    # Continuous grip with a mould split along the inner radius.
    def ring(a,b,shrink=1):
        palm = np.exp(-((sin(a)-.52)/.24)**2)
        radius = 12.9+1.6*cos(40*a)*max(0,-sin(b))+.6*palm
        radius *= shrink
        r = 179+radius*cos(b)
        return [r*cos(a),r*sin(a),1.1*radius*sin(b)-5*sin(a)]
    angles = np.linspace(0,2*pi,120,endpoint=False)
    loft(wheel,rim,[[ring(a,b) for b in np.linspace(0,2*pi,10,endpoint=False)]
                    for a in angles],cyclic=True)
    wheel.pipe(rim,[ring(a,2.73,.917) for a in np.linspace(0,2*pi,161)],.76,5,False)
    wheel.pipe(black,[(0,0,-122),(0,0,-52),(0,0,-31)],[22,24,18],24)

def steering():
    grip()
    rows=[]
    for v in np.r_[-1,-.985,-.972,-.952,-.917,-.862,np.linspace(-.79,.79,15),.862,.917,.952,.972,.985,1]:
        t = abs(v)
        flare = max(0,(t-.82)/.18)**3.3
        half = 23+2*t*t+38*flare
        row = []
        for edge in (1,-1):
            for a in np.linspace(0,pi,6):
                y = -61+edge*(half-10+10*sin(a))
                x = v*((180**2-y*y)**.5-1)
                z = edge*(13.7-2.3*t**7)*cos(a)+4*t**3-3
                row.append([x,y,z])
        rows.append(row)
    loft(wheel,plastic,rows,detail=4)
    # The horn flares toward its base. Very narrow shadow gap below.
    section=[(-39,-17),(13,-20),(21,-15),(22,17),(20,28),(16,32),(-29,32),
             (-38,31),(-41,26),(-41,10),(-39,6)]
    for m,d in [(rubber,-5),(plastic,0)]:
        loft(wheel,m,[[(u*(94+.10*(32-z)),y*(1-.15*u**16)+d,z-3*u*u+d)
                      for y,z in section] for u in (-1,-.994,-.944,-.84,-.55,0,.55,.84,.944,.994,1)],
             crease=(3,5,7,9))

def cushion(back):
    # One skin folded over a tubular frame. Wide seams are pulled down
    # to the hog rings. The centre sinks and the roll over the knee flattens.
    W,L = (241,275) if back else (239,246)
    us = [-1,-.99,-.96,-.88,-.75,-.63,-.606,-.58,-.45,-.21,0]
    profile = [(-1,12),(-1,43),(-.97,54),(-.86,63),(-.63,65),(-.27,62),
               (.2,60),(.57,62),(.85,60),(.98,53),(1,41),(1,14),
               (.99,-20),(.97,-33),(.91,-48),(.58,-47),(.1,-35),(-.45,-42),(-.94,-44),(-1,-32)]
    def seat(x,y,z):
        return (x,y,-z) if back else (x,z,y)
    def curve(u,v,d):
        t = abs(u)
        x = u*(W-(16+13*max(0,-v))*v**6-13*v-15*max(0,v)**3 if back else W-19*v**8)
        y = v*(L-15*t**9)+6*(.5-u*u)
        z = d*(1-.78*t**17)+9*t*t
        if d>0:
            z += (9*np.exp(-((t-.79)/.16)**2)-11*(1-t*t)**3+9)*(1-v**4)
            z -= 5*np.exp(-((t-.606)/.022)**2)
            if not back:
                z -= 9*np.exp(-((v+.84)/.22)**2)*(1-t*t)
        return seat(x,y,z)
    def deform(p):
        x,y,z = p.T if back else p[:,[0,2,1]].T
        u,v = x/W,y/L
        depth = -z if back else z
        # Diagonal creases propagate outwards from loaded stitches.
        pull = abs(u)-.605
        folds = np.sin(23*v-12*pull+np.sin(8*v))+.46*np.sin(42*v+28*pull)
        dent = (1.85*folds*np.exp(-42*pull**2)-2.2*np.exp(-1300*pull**2))
        dent -= 2.6*np.exp(-700*(v+.58-.18*u*u)**2)*np.exp(-6*u*u)
        p[:,2 if back else 1] += (-1 if back else 1)*dent*np.clip(depth/32,0,1)
    def trim(p):
        x,y,z = p.T if back else p[:,[0,2,1]].T
        return np.where((abs(x)<.61*W)&((-z if back else z)>15),cloth,vinyl)
    loft(body,trim,[[curve(u,v,d) for v,d in profile] for u in us+[-u for u in us[-2::-1]]],
         deform=deform,detail=4,back=back)
    # Welt runs around the front perimeter. Stitch returns follow the roll.
    for s in (-1,1):
        pipe(vinyl,[curve(s*.607,v,d-1.3) for v,d in profile[:12]],1.8,6)
        pipe(vinyl,[curve(s*.982,v,d*.77) for v,d in profile[:12]],2.3,7)
        pipe(vinyl,[curve(u,s*.998,10) for u in np.linspace(-.966,.966,19)],2.1,6)
    if not back:
        for s in (-1,1):
            pipe(steel,[(s*178,-47,199),(s*178,-132,185),(s*178,-181,159),
                        (s*178,-181,-146),(s*178,-178,-180),(s*178,-43,-166)],11,8)
            pipe(66,[(s*178,-190,-205),(s*178,-190,210)],9,6)
            pipe(steel,[(s*211,-22,193),(s*227,6,202),(s*218,97,213)],10,8)

if __name__=='__main__':
    screen()
    doors()
    dash()
    with frame((39,0,0)):
        gear()
    floor()
    steering()
    print("Dense triangles",sculpt.dense_count,flush=True)
    data = b'CKP4'+pack('<4f',*pivot)
    data += body.encode(eye=(-275,1205,293))+wheel.encode(eye=(0,120,470))+glass.encode(False)
    transfer,views = trace(body,wheel,pivot)
    data += transfer
    cache = Path("temp/scans")
    cache.mkdir(parents=True,exist_ok=True)
    np.save(cache/"capture",views)
    np.save(cache/"padding",np.vstack([sculpt.seat_maps[k] for k in (False,True)]))
    path = Path('public/models/r4-cabin.bin')
    path.write_bytes(gzip.compress(data,compresslevel=9,mtime=0))
    print(path,len(data),path.stat().st_size)
