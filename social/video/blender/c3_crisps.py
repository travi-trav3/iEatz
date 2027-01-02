# The snack for C3, made for the film (F-036): cinnamon tortilla crisps. Shared by the card picture (c3_food.py)
# and the full bowl at the end of the film (c3_couch.py).
from bkit import *
import numpy as np


def ramp_by(m, src, stops, socket='Base Color'):
    n, l = m.node_tree.nodes, m.node_tree.links; r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for el, (p, c) in zip(e, stops): el.position, el.color = p, (*c, 1)
    l.new(src, r.inputs[0])
    if socket: l.new(r.outputs[0], n['Principled BSDF'].inputs[socket])
    return r


def attr(m, name):
    a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = name; return a.outputs['Fac']


def npmesh(name, pts, faces, material, attrs=None, parent=None):
    me = bpy.data.meshes.new(name); pts = np.asarray(pts, 'f4'); faces = np.asarray(faces, 'i4')
    me.vertices.add(len(pts)); me.vertices.foreach_set('co', pts.ravel()); me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', np.arange(0, faces.size, 4, dtype='i4')); me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', np.ones(len(faces), bool))
    for k, v in (attrs or {}).items(): me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', np.asarray(v, 'f4').ravel())
    me.materials.append(material); o = bpy.data.objects.new(name, me); scene.collection.objects.link(o); o.parent = parent; return o


def waves2(x, y, wl, seed, n=26):
    """Smooth random relief of unit variance at any points: a sum of plane waves near one wavelength."""
    r = np.random.RandomState(seed); out = np.zeros_like(x)
    for _ in range(n):
        a, k, p = r.uniform(0, math.tau), math.tau / wl * r.uniform(0.6, 1.4), r.uniform(0, math.tau); out += np.cos(k * (x * math.cos(a) + y * math.sin(a)) + p)
    return out / math.sqrt(n / 2)


# toasted flour tortilla: pale between the blisters, brown on top of them and at the edges, brushed with honey butter, dusted
crisp_m = mat('crisp', (0.7, 0.4, 0.14), 0.45, **{'Subsurface Weight': 0.10, 'Subsurface Scale': 0.002, 'Coat Weight': 0.14, 'Coat Roughness': 0.30})
def _crisp():
    m = crisp_m; n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    r = ramp_by(m, attr(m, 'brown'), [(0.0, (0.81, 0.52, 0.22)), (0.30, (0.74, 0.395, 0.125)), (0.55, (0.57, 0.225, 0.050)), (0.80, (0.33, 0.115, 0.024)), (1.0, (0.13, 0.042, 0.012))], None); prev = r.outputs[0]
    for sc, lo, hi, amt, c in ((900, 0.54, 0.63, 0.85, (0.24, 0.075, 0.018)), (2300, 0.55, 0.65, 0.75, (0.17, 0.05, 0.012)), (160, 0.50, 0.72, 0.30, (0.34, 0.12, 0.03))):        # the cinnamon
        tx, mr, mx = texture(m, 'ShaderNodeTexNoise', sc), n.new('ShaderNodeMapRange'), n.new('ShaderNodeMixRGB'); tx.inputs['Detail'].default_value = 4
        mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value, mr.inputs['To Max'].default_value = lo, hi, amt
        l.new(tx.outputs[0], mr.inputs['Value']); l.new(mr.outputs[0], mx.inputs[0]); l.new(prev, mx.inputs[1]); mx.inputs[2].default_value = (*c, 1); prev = mx.outputs[0]
    l.new(prev, b.inputs['Base Color']); smudged(m, 0.38, 0.75, 75); bumpy(m, 'ShaderNodeTexNoise', 950, 0.35, 0.0005)
_crisp()


def crisp(seed, R=0.074, sweep=1.0, n=56):
    """One wedge cut from a round tortilla and baked until it curls."""
    r = np.random.RandomState(seed); s, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, n)); s = 1 - (1 - s) ** 1.25; t = np.sign(t) * (1 - (1 - np.abs(t)) ** 1.25)
    R = R * r.uniform(0.86, 1.08); half = sweep * r.uniform(0.46, 0.54); rad = 0.004 + (R - 0.004) * s * (1 + 0.012 * np.sin(3.1 * t + seed)); a = half * t
    x, y = rad * np.cos(a) - R * 0.6, rad * np.sin(a) * (1 + 0.02 * np.sin(5 * s + seed))
    e = np.minimum(np.minimum((1 - np.abs(t)) * half * np.maximum(rad, 0.004), (1 - s) * R), rad - 0.004); th = np.sqrt(np.clip(1 - (1 - np.clip(e / 0.0012, 0, 1)) ** 2, 0, 1))
    bl = np.clip(waves2(x, y, 0.016, seed * 3 + 1) - 0.55, 0, 1.6); sm = np.clip(waves2(x, y, 0.0075, seed * 3 + 2) - 0.8, 0, 1.5); ins = np.clip(e / 0.006, 0, 1)
    puff = (0.0021 * bl + 0.0007 * sm) * ins; fine = 0.00014 * waves2(x, y, 0.0035, seed * 3 + 3)
    c1, c2, tw, ang = r.uniform(-7, 10), r.uniform(-3, 4), r.uniform(-4, 4), r.uniform(0, math.pi); u, v = x * math.cos(ang) + y * math.sin(ang), -x * math.sin(ang) + y * math.cos(ang)
    bend = c1 * u * u + c2 * v * v + tw * u * v + 0.0012 * waves2(x, y, 0.045, seed * 3 + 4)
    top, bot = bend + 0.00085 * th + puff + fine * ins, bend - 0.00085 * th - 0.35 * puff
    br = np.clip(0.20 + 0.34 * bl + 0.26 * sm + 0.34 * np.exp(-e / 0.0035) + 0.13 * waves2(x, y, 0.03, seed * 3 + 5) + 0.07 * waves2(x, y, 0.006, seed * 3 + 6), 0, 1)
    idx = np.arange(n * n).reshape(n, n); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    pts = np.concatenate([np.stack([x, y, top], -1).reshape(-1, 3), np.stack([x, y, bot], -1).reshape(-1, 3)])
    o = npmesh('crisp', pts, np.concatenate([q, q[:, ::-1] + n * n]), crisp_m, dict(brown=np.concatenate([br.ravel(), np.clip(br.ravel() * 0.9 + 0.05, 0, 1)])))
    return o


def drop(make, statics, frames=170):
    """Let crisps fall and come to rest. make() returns the loose ones, statics are bowls or plates (made as meshes)."""
    bpy.ops.rigidbody.world_add(); w = scene.rigidbody_world; w.point_cache.frame_end = frames; w.substeps_per_frame = 24; w.solver_iterations = 30

    def body(o, kind, shape):
        bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(); b = o.rigid_body
        b.type, b.collision_shape, b.use_margin, b.collision_margin, b.friction, b.restitution = kind, shape, True, 0.0003, 0.8, 0.0; return b
    for s in statics: body(s, 'PASSIVE', 'MESH')
    loose = make()
    hulls = []                                                                # the solver gets a light stand-in, the picture keeps the fine one
    for o in loose:
        c = np.array([v.co[:] for v in o.data.vertices]); k = len(c) // 2; g = int(round(math.sqrt(k))); pick = np.linspace(0, g - 1, 8).astype(int); ids = (pick[:, None] * g + pick[None]).ravel()
        h = mesh('hull', np.concatenate([c[ids], c[ids + k]]).tolist(), [(a * 8 + b + q, a * 8 + b + 1 + q, a * 8 + b + 9 + q, a * 8 + b + 8 + q) for q in (0, 64) for a in range(7) for b in range(7)], crisp_m); h.location, h.rotation_euler, h.hide_render = o.location, o.rotation_euler, True; hulls.append(h)
    for o in hulls: b = body(o, 'ACTIVE', 'CONVEX_HULL'); b.mass, b.linear_damping, b.angular_damping = 0.01, 0.35, 0.6
    for f in range(1, frames + 1): scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ms = [(o, h.evaluated_get(dg).matrix_world.copy()) for o, h in zip(loose, hulls)]; bpy.ops.rigidbody.world_remove()
    for o, m in ms: o.matrix_world = m
    for h in hulls: bpy.data.objects.remove(h)
    scene.frame_set(1); bpy.context.view_layer.update(); return loose


DIP = [(0, 0), (0.026, 0), (0.030, 0.002), (0.0455, 0.026), (0.0485, 0.040), (0.0478, 0.0420), (0.0462, 0.0408), (0.0432, 0.027), (0.028, 0.0055), (0, 0.005)]
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); speck_me = bpy.context.object.data; speck_me.materials.append(ink); bpy.data.objects.remove(bpy.context.object)
cin = mat('cinnamon', (0.26, 0.085, 0.02), 0.8)
def speck(x, y, z, s, m):
    o = bpy.data.objects.new('speck', speck_me); scene.collection.objects.link(o); o.location = (x, y, z); o.scale = (s, s * random.uniform(0.6, 1.2), s * 0.6); o.rotation_euler = (random.random() * 6,) * 3; o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m; return o


def yogurt_dip(loc):
    """What is in the small bowl: yogurt, honey, cinnamon, and one crisp standing in it. Returns every piece."""
    # thick yogurt, swirled with a spoon, honey run over it, one crisp standing in it
    N = 420; S = 0.090; a = np.linspace(-S / 2, S / 2, N); X, Y = np.meshgrid(a, a); R = np.hypot(X, Y); T = np.arctan2(Y, X)
    ph = T - R * 190 + 0.5 * waves2(X, Y, 0.05, 4); sw = (0.5 + 0.5 * np.cos(ph)) ** 1.6; env = np.clip(R / 0.010, 0, 1) * np.clip((0.0435 - R) / 0.010, 0, 1)
    Z = 0.0345 + 0.0042 * sw * env + 0.0030 * np.exp(-(R / 0.009) ** 2) + 0.0005 * waves2(X, Y, 0.022, 5) + 0.00010 * waves2(X, Y, 0.005, 6) - 0.0012 * np.clip((R - 0.036) / 0.007, 0, 1)
    yog = mat('yogurt', (0.90, 0.87, 0.80), 0.30, **{'Subsurface Weight': 0.4, 'Subsurface Scale': 0.005, 'Coat Weight': 0.25, 'Coat Roughness': 0.15})
    idx = np.arange(N * N).reshape(N, N); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    # honey: a ribbon that thickens the surface, glossy amber
    t = np.linspace(0, 1, 900); ta = 2 * math.pi * 2.3 * t + 0.6; ra = 0.0335 - 0.0295 * t ** 0.9 + 0.0016 * np.sin(ta * 1.7); hx, hy = ra * np.cos(ta), ra * np.sin(ta) * 0.94
    d = np.full(X.shape, 1.0); w_ = np.zeros(X.shape)
    for i in range(0, 900, 3): di = np.hypot(X - hx[i], Y - hy[i]); m_ = di < d; d = np.where(m_, di, d); w_ = np.where(m_, 0.0017 + 0.0006 * math.sin(i * 0.021), w_)
    pool = np.hypot(X + 0.002, Y - 0.003); d = np.minimum(d / w_, pool / 0.0055 + 0.10 * waves2(X, Y, 0.012, 8)); hm = np.sqrt(np.clip(1 - d ** 2, 0, 1))
    yo = npmesh('yogurt', np.stack([X, Y, Z], -1).reshape(-1, 3), q[(R.ravel() < 0.0450)[q].all(1)], yog); yo.location = loc
    honey = mat('honey', (0.78, 0.30, 0.025), 0.05, **{'Transmission Weight': 0.75, 'IOR': 1.48, 'Coat Weight': 0.5, 'Coat Roughness': 0.03, 'Subsurface Weight': 0.1})
    ho = npmesh('honey', np.stack([X, Y, np.where(d < 1, Z + 0.0014 * hm, Z - 0.0006)], -1).reshape(-1, 3), q[((d.ravel() < 1.10) & (R.ravel() < 0.0425))[q].all(1)], honey); ho.location = loc
    one = crisp(203, 0.066); one.rotation_mode = 'XYZ'; one.rotation_euler = (math.radians(68), math.radians(28), math.radians(18)); one.location = Vector(loc) + Vector((0.020, 0.016, 0.052))
    dusted = []
    for _ in range(520):
        r_, t_ = 0.040 * random.random() ** 0.7, random.uniform(0, 6.28); x, y = r_ * math.cos(t_), r_ * math.sin(t_); i, j = int((y + S / 2) / S * (N - 1)), int((x + S / 2) / S * (N - 1)); dusted.append(speck(loc[0] + x, loc[1] + y, loc[2] + Z[i, j] + (0.0014 * hm[i, j] if d[i, j] < 1 else 0) + 0.0001, random.uniform(0.00012, 0.00038), cin))
    return [yo, ho, one] + dusted
