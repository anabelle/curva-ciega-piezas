"""Small helpers over Blender (bpy as a library). Our frame is y up, facing +z; Blender's is z up, facing -y."""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix

def to_b(v): v = np.asarray(v, float); return np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)
def to_o(v): v = np.asarray(v, float); return np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.threads_mode = 'FIXED'; s.render.threads = 2
    return s

def mesh(name, v, faces, uv=None, smooth=True):
    """uv: per face, per corner coordinates."""
    m = bpy.data.meshes.new(name); m.from_pydata(to_b(v).tolist(), [], [list(map(int, f)) for f in faces]); m.update()
    if uv is not None:
        l = m.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', np.concatenate([np.asarray(u, float).reshape(-1) for u in uv]))
    o = bpy.data.objects.new(name, m); bpy.context.collection.objects.link(o)
    if smooth: m.shade_smooth()
    return o

def coords(o, evaluated=False):
    m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data if evaluated else o.data
    a = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', a); return to_o(a.reshape(-1, 3))

def set_coords(o, v): o.data.vertices.foreach_set('co', to_b(v).reshape(-1)); o.data.update()

def faces(o): return [list(p.vertices) for p in o.data.polygons]
def corner_uv(o):
    a = np.empty(len(o.data.loops) * 2); o.data.uv_layers.active.data.foreach_get('uv', a); a = a.reshape(-1, 2)
    return [a[p.loop_start:p.loop_start + p.loop_total] for p in o.data.polygons]

def active(o):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
def apply(o, mod=None):
    active(o)
    for m in [mod] if mod else [m.name for m in o.modifiers]: bpy.ops.object.modifier_apply(modifier=m)
def subdivide(o, n=1, simple=False):
    if not n: return o
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = n; m.subdivision_type = 'SIMPLE' if simple else 'CATMULL_CLARK'; apply(o, m.name); return o
def weld(o, d=1e-5):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=d); b.to_mesh(o.data); b.free(); return o

def moves(o, frames):
    """Shape keys: {frame: vertices}. The collider or the pinned cloth follows them."""
    o.shape_key_add(name='Basis')
    for i, (f, v) in enumerate(sorted(frames.items())):
        k = o.shape_key_add(name=f'k{i}'); k.data.foreach_set('co', to_b(v).reshape(-1).astype(np.float32))
    fs = sorted(frames)
    for i, f in enumerate(fs):
        k = o.data.shape_keys.key_blocks[f'k{i}']
        for g in ([fs[i - 1]] if i else []) + [f] + ([fs[i + 1]] if i + 1 < len(fs) else []):
            k.value = 1. if g == f else 0.; k.keyframe_insert('value', frame=g)
    act = o.data.shape_keys.animation_data.action
    for layer in act.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for c in bag.fcurves:
                    for p in c.keyframe_points: p.interpolation = 'LINEAR'
    return o

def solid(o, thick=.004, friction=8.):
    o.modifiers.new('c', 'COLLISION'); c = o.collision; c.thickness_outer = thick; c.thickness_inner = .02; c.cloth_friction = friction; c.damping = .6
    return o

def cloth(o, frames, mass=.3, stiff=15., bend=.5, shear=5., damp=5., quality=8, dist=.004, self_dist=.004, pin=None, shrink=0., rest=None, bending='ANGULAR', gravity=1., air=1.):
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings; c = m.collision_settings
    s.quality, s.mass, s.air_damping = quality, mass, air
    s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = shear; s.bending_model = bending; s.bending_stiffness = bend
    s.tension_damping = s.compression_damping = s.shear_damping = damp; s.bending_damping = .5
    s.effector_weights.gravity = gravity; s.shrink_min = shrink
    if pin is not None:
        g = o.vertex_groups.new(name='pin')
        for i, w in enumerate(pin):
            if w > 0: g.add([i], float(w), 'REPLACE')
        s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.
    c.collision_quality = 4; c.distance_min = dist; c.use_self_collision = self_dist > 0; c.self_distance_min = self_dist; c.self_friction = 5.
    m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    scene = bpy.context.scene; scene.frame_start, scene.frame_end = 1, frames
    for f in range(1, frames + 1): scene.frame_set(f)
    v = coords(o, True)
    o.modifiers.remove(m)
    if o.data.shape_keys: o.shape_key_clear()
    set_coords(o, v)
    return v

def clay(path, objects, views, size=(900, 1200), samples=24, sun=(-.62, .42, .66), colour=(.42, .4, .38), colours=None, strength=3.2):
    """Grey pictures. views: [(eye, look, fov)], in our frame."""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True
    s.render.resolution_x, s.render.resolution_y = size; s.view_settings.view_transform = 'AgX'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .65, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    for i, o in enumerate(objects):
        if colours is None or colours[i] is not None:
            c = colour if colours is None else colours[i]
            m = bpy.data.materials.new('clay'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = .75
            o.data.materials.clear(); o.data.materials.append(m)
        o.hide_render = False
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.angle = .01; l.color = (1, .93, .82); lo = bpy.data.objects.new('sun', l); bpy.context.collection.objects.link(lo)
    lo.rotation_mode = 'QUATERNION'; lo.rotation_quaternion = Vector(to_b(np.array(sun))).to_track_quat('Z', 'Y')
    g = bpy.data.meshes.new('floor'); g.from_pydata([(-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('floor', g); bpy.context.collection.objects.link(go)
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); bpy.context.collection.objects.link(co); s.camera = co; co.rotation_mode = 'QUATERNION'; cam.sensor_fit = 'VERTICAL'; cam.clip_start = .01
    out = []
    for i, (eye, look, fov) in enumerate(views):
        e, t = Vector(to_b(np.array(eye, float))), Vector(to_b(np.array(look, float)))
        co.location = e; co.rotation_quaternion = (e - t).to_track_quat('Z', 'Y'); cam.angle = math.radians(fov)
        s.render.filepath = f'{path}-{i}.png'; bpy.ops.render.render(write_still=True); out.append(s.render.filepath)
    for o in (lo, go, co): bpy.data.objects.remove(o)
    return out

def attributes(o, **a):
    """Numbers per vertex that go along when the mesh is subdivided."""
    for k, x in a.items():
        x = np.asarray(x, float).reshape(len(o.data.vertices), -1)
        for i in range(x.shape[1]):
            m = o.data.attributes.new(f'{k}#{i}', 'FLOAT', 'POINT'); m.data.foreach_set('value', x[:, i].astype(np.float32))
    return o
def attribute(o, k):
    out = []
    while f'{k}#{len(out)}' in o.data.attributes:
        a = np.empty(len(o.data.vertices), np.float32); o.data.attributes[f'{k}#{len(out)}'].data.foreach_get('value', a); out.append(a)
    return np.stack(out, 1).astype(float)
def normals(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('normal', a); return to_o(a.reshape(-1, 3))
def unwrap(o, angle=66, margin=.01):
    active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=margin); bpy.ops.object.mode_set(mode='OBJECT'); return o

def trim(o, keep, rounds=6):
    """Cuts a piece by a rule on where its faces are on the upright body; the cut edge follows a line, not the squares of the mesh."""
    h = attribute(o, 'home'); ff = faces(o); b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[b.faces[i] for i in range(len(ff)) if not keep(h[ff[i]].mean(0))], context='FACES'); b.to_mesh(o.data); b.free()
    return even_rim(o, rounds)
def even_rim(o, rounds=6):
    count = {}
    for a in faces(o):
        for i in range(len(a)): z = (min(a[i], a[(i + 1) % len(a)]), max(a[i], a[(i + 1) % len(a)])); count[z] = count.get(z, 0) + 1
    e = np.array([z for z, c in count.items() if c == 1]); x = coords(o)
    for _ in range(rounds):
        s, m = np.zeros_like(x), np.zeros(len(x)); np.add.at(s, e[:, 0], x[e[:, 1]]); np.add.at(s, e[:, 1], x[e[:, 0]]); np.add.at(m, e.ravel(), 1); k = m > 0; x[k] = .5 * x[k] + .5 * s[k] / m[k][:, None]
    set_coords(o, x); return o
