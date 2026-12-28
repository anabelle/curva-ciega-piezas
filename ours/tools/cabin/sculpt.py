"""Closed Catmull-Clark cages. All dimensions in millimetres."""
import bpy
import numpy as np
from scipy.spatial import cKDTree
from mesh import unit

dense_count = 0
seat_maps = {}
bpy.context.scene.render.threads_mode = 'FIXED'
bpy.context.scene.render.threads = 3

def loft(target, material, rings, *, cyclic=False, crease=(), detail=3, deform=None, back=None):
    """Sweep control loops. Sample the dense limit surface on a coarser topology."""
    global dense_count
    h,w,_ = np.shape(rings)
    points = np.reshape(rings,(-1,3))
    faces = []
    for k in range(h if cyclic else h-1):
        a,b = k*w,(k+1)%h*w
        for j in range(w):
            i = (j+1)%w
            faces.append((a+j,a+i,b+i,b+j))
    if not cyclic:
        faces.extend([tuple(reversed(range(w))),tuple(range((h-1)*w,h*w))])
    # Winding of mirrored sections and sections developed around other axes.
    a,b,c = points[np.array(faces[:(h-1)*w])[:,:3]].transpose(1,0,2)
    if np.sum(np.cross(b-a,c-a)*(a-points.mean(0))) < 0:
        faces = [f[::-1] for f in faces]
    mesh = bpy.data.meshes.new('cage')
    mesh.from_pydata(points.tolist(),[],faces)
    if crease:
        weights = mesh.attributes.new('crease_edge','FLOAT','EDGE')
        for e in mesh.edges:
            a,b = e.vertices
            if a%w == b%w and a%w in crease:
                weights.data[e.index].value = .48
    obj = bpy.data.objects.new('part',mesh)
    bpy.context.collection.objects.link(obj)
    sub = obj.modifiers.new('forms','SUBSURF')
    sub.use_limit_surface = True
    def sample(level):
        sub.levels = level
        geo = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        p = np.empty(len(geo.vertices)*3,'f')
        geo.vertices.foreach_get('co',p)
        geo.calc_loop_triangles()
        t = np.empty(len(geo.loop_triangles)*3,'i')
        geo.loop_triangles.foreach_get('vertices',t)
        return p.reshape(-1,3),t.reshape(-1,3)
    low,tri = sample(1)
    dense,t = sample(detail)
    bpy.data.objects.remove(obj,do_unlink=True)
    bpy.data.meshes.remove(mesh)
    dense_count += len(t)
    # Correspondence before sculpting. Preserve thin folds on opposite sides.
    take = cKDTree(dense).query(low)[1]
    if deform:
        deform(dense)
    a,b,c = dense[t].transpose(1,0,2)
    normals = np.zeros_like(dense)
    face = unit(np.cross(b-a,c-a))
    for i in range(3):
        np.add.at(normals,t[:,i],face)
    normals = unit(normals)
    # Bake concave edge angles and high normals into vertex maps. Convex
    # crowns get no cavity. Average the signed bend over the one-ring.
    i = t[:,0]
    edges = np.column_stack((t[:,1],t[:,2],i)).ravel()
    source = t.ravel()
    angle = (unit(dense[edges]-dense[source])*normals[source]).sum(1)
    bend = np.bincount(source,angle)/np.maximum(1,np.bincount(source))
    if back is not None and back not in seat_maps:
        seat_maps[back] = upholstery(dense,normals,bend,back)
    cavity = np.clip(1-2.3*bend[take],.59,1)
    p,n = dense[take],normals[take]
    # Split material islands only at the upholstery seams.
    tags = material(p[tri].mean(1)) if callable(material) else np.full(len(tri),material)
    for tag in np.unique(tags):
        ids,ix = np.unique(tri[tags==tag],return_inverse=True)
        start = len(target.verts)
        target.verts.extend(np.column_stack((p[ids]@target.matrix.T+target.origin,
            n[ids]@target.matrix.T,np.full(len(ids),tag),np.zeros((len(ids),2)),
            np.full(len(ids),target.role))))
        target.tris.extend((ix.reshape(-1,3)+start).tolist())
        target.cavity.update(enumerate(cavity[ids],start))

def upholstery(points,normals,bend,back):
    # Develop front surfaces in seat space. Store the high frequency
    # residual only, the large rolls already have their own normals.
    from scipy.ndimage import gaussian_filter
    axis = 2 if back else 1
    select = points[:,axis]*(-1 if back else 1)>21
    uv = points[select][:,[0,3-axis]]
    y,x = np.mgrid[:256,:512]
    query = np.stack(((x+.5-256)*.96,(y+.5-128)*2.16),2)
    distance,ids = cKDTree(uv).query(query)
    n = normals[select][ids][:,:,[0,3-axis]]
    residual = n-gaussian_filter(n,(2,4,0))
    cavity = np.maximum(0,bend[select][ids])
    result = np.dstack((.5+residual*1.75,1-4*cavity,.5+cavity))
    result[distance>6] = [.5,.5,1,.5]
    return np.clip(result,0,1)
