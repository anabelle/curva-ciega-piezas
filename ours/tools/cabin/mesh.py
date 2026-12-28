"""Cabin modelling in millimetres, +Z toward the driver. CKP vertex layout."""
from math import sin, cos, pi
from struct import pack
from contextlib import contextmanager
import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh

def rotate(axis, a):
    r = np.eye(3)
    i, j = (axis+1)%3, (axis+2)%3
    r[i,i] = r[j,j] = cos(a)
    r[i,j], r[j,i] = -sin(a), sin(a)
    return r

def unit(v):
    return v / np.maximum(1e-10, np.linalg.norm(v, axis=-1, keepdims=True))

class Mesh:
    def __init__(self):
        self.verts, self.tris = [], []
        self.cavity = {}
        self.matrix, self.origin, self.role = np.eye(3), np.zeros(3), 0

    @contextmanager
    def frame(self, at=(0,0,0), axis=0, angle=0, role=None):
        old = self.matrix, self.origin, self.role
        self.origin = self.origin + self.matrix @ at
        self.matrix = self.matrix @ rotate(axis, angle)
        if role is not None:
            self.role = role
        yield
        self.matrix, self.origin, self.role = old

    def grid(self, m, p, n=None, uv=None):
        p = np.asarray(p, float)
        h,w,_ = p.shape
        if n is None:
            n = unit(np.cross(np.gradient(p,axis=1), np.gradient(p,axis=0)))
        if uv is None:
            uv = np.stack(np.meshgrid(np.linspace(0,1,w), np.linspace(0,1,h)), axis=-1)
        ix = len(self.verts)
        pts = p.reshape(-1,3) @ self.matrix.T + self.origin
        norm = np.broadcast_to(n,p.shape).reshape(-1,3) @ self.matrix.T
        self.verts.extend(np.column_stack((pts,norm,np.full(len(pts),m),
                                           np.reshape(uv,(-1,2)),np.full(len(pts),self.role))))
        for i in range(h-1):
            for j in range(w-1):
                a = ix+i*w+j
                self.tris.extend(((a,a+1,a+w),(a+w,a+1,a+w+1)))

    def box(self, m, c, dims, bevel=0, cuts=1, skip=()):
        # Project a subdivided cube onto its rounded core. Long faces get
        # interior samples so the contact bake doesn't darken a whole shelf.
        half = np.array(dims)*.5
        b = min(bevel, min(half)*.95)
        core = half-b
        def steps(k):
            t = np.linspace(-core[k],core[k],max(2, cuts, int(core[k]/49)+1) if b else cuts+1)
            return np.r_[-half[k],t,half[k]] if b else t
        for k in range(3):
            i,j = (k+1)%3, (k+2)%3
            for side in (-1,1):
                if side*(k+1) in skip:
                    continue
                u,v = np.meshgrid(steps(i), steps(j))
                p = np.zeros((*u.shape,3))
                p[:,:,i],p[:,:,j],p[:,:,k] = u,v,side*half[k]
                if b:
                    inside = np.clip(p,-core,core)
                    n = unit(p-inside)
                    p = inside+b*n
                else:
                    n = side*np.eye(3)[k]
                self.grid(m,p+c,n)

    def pipe(self,m,path,r,sides=10,cap=True):
        points = np.array(path,float)
        d = unit(np.gradient(points,axis=0))
        radius = np.broadcast_to(r,(len(path),))
        a = np.eye(3)[np.argmin(abs(d[0]))]
        t = np.linspace(0,2*pi,sides+1)[:,None]
        rings, normals = [], []
        slope = np.gradient(radius)/np.linalg.norm(np.gradient(points,axis=0),axis=1)
        for p,v,size,s in zip(points,d,radius,slope):
            a = unit(a-v*np.dot(a,v))
            n = np.cos(t)*a+np.sin(t)*np.cross(v,a)
            rings.append(p+size*n)
            normals.append(unit(n-v*s))
        self.grid(m,rings,normals)
        if cap:
            for k in (0,-1):
                ix = len(self.verts)
                normal = self.matrix @ (d[k] if k else -d[k])
                for p in rings[k][:-1]:
                    self.verts.append([*(self.matrix@p+self.origin), *normal,m,0,0,self.role])
                self.tris.extend((ix,ix+i,ix+i+1) for i in range(1,sides-1))

    def encode(self,bake=True,eye=None):
        a = np.array(self.verts)
        p,n = a[:,:3],a[:,3:6]
        t = np.array(self.tris,np.int32)
        assert len(p)<65536
        ao = occlusion(p,n,t) if bake else np.ones(len(p))
        for i,bend in self.cavity.items():
            ao[i] *= bend
        if eye is not None:
            # Submit near surfaces first so the depth test can reject the
            # bulkhead and door skins behind the trim before shading them.
            distance = np.linalg.norm(p-eye,axis=1)
            t = t[np.argsort(distance[t].mean(axis=1)//48,kind='stable')]
        print(len(p),'vertices',len(t),'triangles')
        data = bytearray(pack('<II',len(p),t.size))
        for v,shade in zip(a,ao):
            x,y,z,i,j,k,m,u,w,role = v
            data.extend(pack('<3h3bB2hBB',round(x*12),round(y*12),round(z*12),
                        round(i*127),round(j*127),round(k*127),int(m),
                        round(u*8192),round(w*8192),round(255*shade),int(role)))
        return data+t.astype('<u2').tobytes()

def occlusion(p,n,t):
    scene = rtcore_scene.EmbreeScene()
    mesh = TriangleMesh(scene,p.astype('f'),t)
    up = np.where(abs(n[:,1:2])<.9,[0,1,0],[1,0,0])
    a = unit(np.cross(n,up))
    b = np.cross(n,a)
    total = 0
    count = 48
    start = (p+n*.55).astype('f')
    for j in range(count):
        r = ((j+.5)/count)**.5
        phi = j*2.39996323
        d = (r*(a*cos(phi)+b*sin(phi))+(1-r*r)**.5*n).astype('f')
        hit = scene.run(start,d,query='DISTANCE')
        total += np.clip(1-hit/142,0,1)**2
    return np.maximum(.16,1-1.12*total/count)
