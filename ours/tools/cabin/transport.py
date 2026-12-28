"""Diffuse transport on the fixed shell, millimetres. No glazing in the BVH."""
import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from mesh import unit, rotate

def trace(body,wheel,pivot,samples=96,open_car=False):
    va,vb=np.array(body.verts),np.array(wheel.verts)
    vb[:,:3]=vb[:,:3]@rotate(0,pivot[3]).T+np.array(pivot[:3])*1000
    vb[:,3:6]=vb[:,3:6]@rotate(0,pivot[3]).T
    v=np.vstack((va,vb))
    p,n,m=v[:,:3],v[:,3:6],v[:,6]
    t=np.vstack((body.tris,np.array(wheel.tris)+len(va))).astype('i')
    scene=rtcore_scene.EmbreeScene()
    mesh=TriangleMesh(scene,p.astype('f'),t)
    start=(p+n*.64).astype('f')
    # Stratified cosine hemisphere. Cache form factors as lists of hit
    # triangles, then gather radiance back from their three vertices.
    tangent=unit(np.cross(n,np.where(abs(n[:,1:2])<.9,[0,1,0],[1,0,0])))
    bitangent=np.cross(n,tangent)
    hits=np.empty((samples,len(v)),np.int32)
    sky=np.zeros((len(v),4))
    axes=unit(np.array([[0,.34,-1],[-1,.34,0],[1,.34,0],[0,.34,1]]))
    for i in range(samples):
        a=i*2.39996323
        r=np.sqrt((i+.5)/samples)
        d=(r*(tangent*np.cos(a)+bitangent*np.sin(a))+np.sqrt(1-r*r)*n).astype('f')
        hits[i]=scene.run(start,d)
        # The model ends just aft of the B posts. Reject downward
        # openings below the floor and attenuate the open rear.
        miss=hits[i]<0
        side=np.argmax(d[miss]@axes.T,axis=1)
        sky[miss,side]+=np.clip(.79+.69*d[miss,1],.12,1)*(1 if open_car else np.where(side==3,.62,1))/samples
    albedo=np.full((len(v),3),.105)
    for tag,c in {81:(.59,.057,.025),82:(.149,.143,.132),83:.046,84:.088,85:.061,
                  86:(.34,.32,.29),87:(.66,.61,.51),88:.075,18:(.61,.069,.03)}.items():
        albedo[m==tag]=c
    if open_car:
        albedo[m==101]=.38
        albedo[m==103]=.036
        albedo[m==104]=.42
    sun=np.zeros_like(sky)
    for k,d in enumerate(axes):
        clear=scene.run(start,np.broadcast_to(d,start.shape).astype('f'))<0
        sun[:,k]=np.maximum(0,n@d)*clear
    # RGB sky bounce, plus four separate solar transfer coefficients.
    flux=np.column_stack((np.repeat(sky.sum(1)[:,None],3,axis=1),sun))
    rho=np.column_stack((albedo,np.repeat(albedo.mean(1)[:,None],4,axis=1)))
    indirect=np.zeros_like(flux)
    for bounce in range(2):
        source=(flux*rho)[t].mean(axis=1).astype('f')
        lut=np.vstack((source,np.zeros((1,7),'f')))
        flux=sum(lut[row] for row in hits)/samples
        indirect+=flux
    # Square root encoding protects dim interiors.
    packed=np.rint(np.sqrt(np.clip(np.column_stack((sky,indirect,np.zeros(len(v)))),0,1))*255).astype('u1')
    if open_car:return packed.tobytes(),None
    return packed.tobytes(),environment(scene,t,albedo,sky,indirect)

def environment(scene,t,albedo,sky,indirect):
    # Two lat-long captures from beside the lever and in front of the dial.
    # Keep openings in alpha so a live view of the road can shine through.
    y,x=np.mgrid[:256,:512]
    lon,lat=(x+.5)*np.pi/256-np.pi,(y+.5)*np.pi/256-np.pi/2
    rays=np.stack((np.sin(lon)*np.cos(lat),np.sin(lat),np.cos(lon)*np.cos(lat)),2)
    rays=rays.reshape(-1,3).astype('f')
    rgb=albedo*(.22+sky.sum(1)[:,None]*1.9+indirect[:,:3]*2.8)
    table=np.vstack((rgb[t].mean(1),np.zeros(3)))
    images=[]
    for eye in [(86,904,-144),(-289,954,-276)]:
        hits=scene.run(np.broadcast_to(eye,rays.shape).astype('f'),rays)
        view=np.column_stack((np.sqrt(table[hits]),hits<0)).reshape(256,512,4)
        images.append(np.clip(view,0,1))
    return np.vstack(images)
