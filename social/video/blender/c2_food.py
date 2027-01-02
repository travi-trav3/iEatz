# The two dishes for C2, made for the film (F-036): modelled and photographed here, then printed on the recipe cards.
#   python c2_food.py <out folder> --frames 0 --w 1000 --samples 200      0 = eggs in tomato sauce, 1 = crispy potatoes and jammy eggs
import sys
from bkit import *
import numpy as np

DISH = frame_list(args.frames)[0]
scene.render.resolution_y = round(args.w * 1.0)
rg = np.random.RandomState(5 + DISH)


def fields(n, size, waves, seed=0):
    """Smooth random relief on an n x n grid `size` metres wide; waves = [(wavelength m, height)]."""
    r = np.random.RandomState(seed); f = np.fft.fftfreq(n, size / n); k = np.hypot(*np.meshgrid(f, f)); out = np.zeros((n, n))
    for wl, h in waves:
        g = np.fft.ifft2(np.fft.fft2(r.randn(n, n)) * np.exp(-((k * wl - 1) / 0.45) ** 2)).real
        out += h * g / g.std()
    return out


def grid(name, size, z, material, mask=None, attrs=None):
    n = z.shape[0]; a = np.linspace(-size / 2, size / 2, n); X, Y = np.meshgrid(a, a)
    idx = np.arange(n * n).reshape(n, n); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    if mask is not None:
        q = q[mask.reshape(-1)[q].all(1)]
    me = bpy.data.meshes.new(name); me.vertices.add(n * n); me.vertices.foreach_set('co', np.stack([X, Y, z], -1).astype('f4').ravel())
    me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype('i4'))
    me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i4'))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool))
    for k, v in (attrs or {}).items():
        me.attributes.new(k, 'FLOAT', 'POINT').data.foreach_set('value', v.astype('f4').ravel())
    me.materials.append(material); o = bpy.data.objects.new(name, me); scene.collection.objects.link(o); return o


def ramp_by(m, src, stops, socket='Base Color'):
    n, l = m.node_tree.nodes, m.node_tree.links; r = n.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(0.5)
    for el, (p, c) in zip(e, stops): el.position, el.color = p, (*c, 1)
    l.new(src, r.inputs[0])
    if socket: l.new(r.outputs[0], n['Principled BSDF'].inputs[socket])
    return r


def attr(m, name):
    a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = name; return a.outputs['Fac']


# ---- parsley ----
leafm = mottled(mat('parsley', (0.05, 0.16, 0.02), 0.45, **{'Subsurface Weight': 0.15, 'Subsurface Scale': 0.002}), (0.035, 0.12, 0.012), (0.10, 0.25, 0.035), 220)


def chopped(n, R, height):
    """Chopped parsley: small curled scraps, no whole leaves."""
    for k in range(n):
        rr, t = R * math.sqrt(random.random()), random.uniform(0, 6.28); x, y = rr * math.cos(t), rr * math.sin(t); s = random.uniform(0.0009, 0.0026) * (1.25 if k % 7 == 0 else 1)
        m = random.randint(6, 9); sp_, ben = random.uniform(0.45, 1.0), random.uniform(-0.5, 0.5); ring = []
        for i in range(m):
            a = math.tau * i / m; q = random.uniform(0.55, 1.15); ring.append((q * math.cos(a) * s, q * math.sin(a) * s * sp_, s * ben * math.cos(a) ** 2 + random.uniform(-0.12, 0.12) * s))
        o = mesh('chopped', [(0, 0, 0)] + ring, [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)], leafm); o.location = (x, y, height(x, y) + 0.0006); o.rotation_euler = (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), random.uniform(0, 6.28))


def diced(n, R, height, mt, skip, sink):
    """Soft cooked onion: small curved, slightly translucent squares."""
    k = 0
    while k < n:
        rr, t = R * math.sqrt(random.random()), random.uniform(0, 6.28); x, y = rr * math.cos(t), rr * math.sin(t)
        if skip(x, y): continue
        k += 1; w_, h_, cv = random.uniform(0.0028, 0.0050), random.uniform(0.0022, 0.0036), random.uniform(0.15, 0.45); pts, fs = [], []; m = 8
        for j in range(m + 1):
            for i in range(m + 1):
                u, v = 2 * i / m - 1, 2 * j / m - 1; q = (1 - 0.13 * v * v) ; pts.append((u * w_ * q, v * h_ * (1 - 0.13 * u * u), -cv * w_ * u * u + 0.0002 * math.sin(5 * v + k)))
                if i and j: b = j * (m + 1) + i; fs.append((b - m - 2, b - m - 1, b, b - 1))
        o = mesh('onion', pts, fs, mt); so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = 0.0011; be = o.modifiers.new('b', 'SUBSURF'); be.levels = be.render_levels = 1
        o.location = (x, y, height(x, y) + 0.0012 + sink); o.rotation_euler = (random.uniform(-0.35, 0.35), random.uniform(-0.35, 0.35), random.uniform(0, 6.28))


def specks(n, where, mt, lo, hi):
    for _ in range(n):
        x, y, z = where(); d = bpy.data.objects.new('speck', speck_mesh); scene.collection.objects.link(d)
        d.location = (x, y, z); s = random.uniform(lo, hi); d.scale = (s, s * random.uniform(0.6, 1.2), s * 0.6); d.rotation_euler = (random.random() * 6,) * 3
        d.material_slots[0].link = 'OBJECT'; d.material_slots[0].material = mt


bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); speck_mesh = bpy.context.object.data
speck_mesh.materials.append(ink); bpy.data.objects.remove(bpy.context.object)
pepper = mat('pepper', (0.025, 0.018, 0.012), 0.7); flake = mat('chilli', (0.45, 0.03, 0.008), 0.4)
salt = mat('salt', (0.9, 0.9, 0.88), 0.2, **{'Transmission Weight': 0.4})

board = bumpy(mottled(mat('linen', (0.55, 0.52, 0.46), 0.9), *[((0.34, 0.25, 0.165), (0.42, 0.32, 0.22)), ((0.055, 0.085, 0.075), (0.085, 0.12, 0.105))][DISH], 30), 'ShaderNodeTexNoise', 900, 0.4, 0.0006)
box('table', (1.6, 1.6, 0.02), (0, 0, -0.0105), board, 0)
yolkm = mat('yolk', (0.95, 0.42, 0.02), 0.16, **{'Subsurface Weight': 0.35, 'Subsurface Scale': 0.006, 'Coat Weight': 0.5, 'Coat Roughness': 0.04})
whitem = mat('egg white', (0.90, 0.88, 0.82), 0.24, **{'Subsurface Weight': 0.35, 'Subsurface Scale': 0.005, 'Coat Weight': 0.35, 'Coat Roughness': 0.08})

if DISH == 0:
    # a small iron skillet, tomato sauce, two eggs poached in it
    iron = bumpy(mat('iron', (0.022, 0.021, 0.020), 0.42, **{'Metallic': 0.3}), 'ShaderNodeTexNoise', 420, 0.35, 0.0006)
    lathe('pan', [(0, 0), (0.082, 0), (0.086, 0.002), (0.099, 0.036), (0.1005, 0.0385), (0.0985, 0.0400), (0.0965, 0.0385), (0.084, 0.006), (0, 0.004)], iron, None, 160)
    h = box('handle', (0.028, 0.13, 0.011), (0, 0.158, 0.0335), iron, 0.005); h.rotation_euler = (0, 0, 0)
    piv = group((0, 0, 0), (0, 0, math.radians(-38))); h.parent = piv
    S, n = 0.196, 1000; a = np.linspace(-S / 2, S / 2, n); X, Y = np.meshgrid(a, a); R = np.hypot(X, Y)
    lump = fields(n, S, [(0.030, 1.0), (0.016, 0.7)], 3) / 1.25; fine = fields(n, S, [(0.0065, 1), (0.0035, .35)], 4); soft = fields(n, S, [(0.022, 1)], 8); grain = fields(n, S, [(0.0016, 1)], 31)
    chunk = np.clip((fields(n, S, [(0.019, 1), (0.010, 0.25)], 21) - 0.95) / 0.6, 0, 1); chunk = chunk * chunk * (3 - 2 * chunk)          # bits of tomato standing out of a loose sauce
    level = 0.0255 + 0.0010 * np.clip((R - 0.086) / 0.009, 0, 1)                    # the sauce climbs the side of the pan a little
    z = level + 0.00080 * lump + 0.0013 * chunk + 0.00013 * fine + 0.00002 * grain; bed = level + 0.0003 * soft
    oil = np.clip(-lump * 0.5 + 0.1, 0, 1)
    zs = z.copy(); white = np.zeros_like(z); yolk = np.zeros_like(z); edge = fields(n, S, [(0.030, 1), (0.014, 0.45), (0.007, 0.12)], 9)
    for cx, cy, r0, yx, yy, yr in ((-0.033, 0.020, 0.0385, -0.030, 0.024, 0.0172), (0.036, -0.026, 0.0380, 0.033, -0.022, 0.0168)):
        d = np.hypot(X - cx, (Y - cy) * 1.1) + 0.0037 * edge
        w = np.clip((r0 - d) / 0.012, 0, 1); w = w * w * (3 - 2 * w)
        dy = np.hypot(X - yx, Y - yy); dome = np.sqrt(np.clip(1 - (dy / yr) ** 2, 0, 1))
        skirt = np.exp(-np.clip(dy - yr, 0, 1) / 0.0035)
        zw = bed - 0.0016 + 0.0030 * np.clip((r0 * 0.97 - d) / 0.018, 0, 1) ** 0.8 + 0.0003 * soft; near = np.clip((0.0215 - np.hypot(X - yx, Y - yy)) / 0.003, 0, 1); zw = np.maximum(zw, (bed + 0.0010) * near); over = np.maximum(np.clip((r0 * 0.97 - d) / 0.002, 0, 1) / (1 + np.exp(-(zw - zs) / 0.00022)), near); z = z * (1 - over) + zw * over + 0.0016 * skirt * (dy > yr) + (dy <= yr) * (0.0016 + 0.0080 * dome)
        white = np.maximum(white, over); yolk = np.maximum(yolk, np.clip((yr - dy) / 0.0012, 0, 1))
    white *= 1 - 0.35 * np.clip(fields(n, S, [(0.016, 1), (0.007, 0.4)], 12) - 1.0, 0, 1)
    sauce = mat('sauce', (0.5, 0.05, 0.01), 0.22, **{'Subsurface Weight': 0.10, 'Subsurface Scale': 0.003, 'Coat Weight': 0.35, 'Coat Roughness': 0.10}); smudged(sauce, 0.16, 0.50, 55)
    sr = ramp_by(sauce, attr(sauce, 'lump'), [(0.0, (0.13, 0.010, 0.002)), (0.34, (0.27, 0.026, 0.005)), (0.60, (0.40, 0.050, 0.009)), (1.0, (0.50, 0.062, 0.012))])
    nt, L = sauce.node_tree, sauce.node_tree.links
    ms1, ms2 = nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeMixShader')
    def copy_bsdf(src):
        b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        for i in src.node_tree.nodes['Principled BSDF'].inputs:
            if hasattr(i, 'default_value') and i.name in b.inputs: b.inputs[i.name].default_value = i.default_value
        return b
    bw, by = copy_bsdf(whitem), copy_bsdf(yolkm)
    yr_ = ramp_by(sauce, attr(sauce, 'yolkh'), [(0, (0.86, 0.42, 0.07)), (0.35, (0.90, 0.28, 0.010)), (1, (0.90, 0.24, 0.005))], None); L.new(yr_.outputs[0], by.inputs['Base Color'])
    L.new(attr(sauce, 'white'), ms1.inputs[0]); L.new(nt.nodes['Principled BSDF'].outputs[0], ms1.inputs[1]); L.new(bw.outputs[0], ms1.inputs[2])
    L.new(attr(sauce, 'yolk'), ms2.inputs[0]); L.new(ms1.outputs[0], ms2.inputs[1]); L.new(by.outputs[0], ms2.inputs[2]); L.new(ms2.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    grid('sauce', S, z, sauce, R < 0.0945, dict(lump=np.clip(0.36 + 0.20 * lump + 0.30 * chunk + 0.07 * fine, 0, 1), white=white, yolk=yolk, yolkh=yolk))
    H = lambda x, y: z[int((y + S / 2) / S * (n - 1)), int((x + S / 2) / S * (n - 1))]
    isw = lambda x, y: white[int((y + S / 2) / S * (n - 1)), int((x + S / 2) / S * (n - 1))]
    oni = mat('onion', (0.66, 0.115, 0.030), 0.24, **{'Transmission Weight': 0.5, 'Subsurface Weight': 0.3, 'Subsurface Scale': 0.003, 'Coat Weight': 0.4, 'Coat Roughness': 0.1})
    diced(46, 0.084, H, oni, lambda x, y: isw(x, y) > 0.02, -0.0010)
    chopped(150, 0.083, H)
    def top():
        rr, t = 0.082 * math.sqrt(random.random()), random.uniform(0, 6.28); x, y = rr * math.cos(t), rr * math.sin(t); return x, y, H(x, y) + 0.0002
    specks(150, top, pepper, 0.00025, 0.0007); specks(260, top, flake, 0.0002, 0.0005); specks(60, top, salt, 0.0002, 0.0005)
    tgt = (0, 0.002, 0.02)
else:
    # crisp potato pieces piled on a plate, two soft-boiled eggs halved on top
    lathe('plate', [(0, 0.004), (0.070, 0.004), (0.078, 0.007), (0.112, 0.017), (0.1155, 0.0188), (0.1165, 0.0205), (0.1145, 0.0212), (0.110, 0.0203), (0.078, 0.0115), (0.069, 0.009), (0, 0.0085)], ceramic, None, 192)
    fried = mat('potato', (0.75, 0.42, 0.11), 0.42, **{'Subsurface Weight': 0.12, 'Subsurface Scale': 0.003, 'Coat Weight': 0.25, 'Coat Roughness': 0.2})
    ramp_by(fried, attr(fried, 'brown'), [(0.0, (0.82, 0.53, 0.17)), (0.42, (0.74, 0.39, 0.085)), (0.72, (0.47, 0.18, 0.028)), (1.0, (0.20, 0.06, 0.012))])
    bumpy(fried, 'ShaderNodeTexNoise', 330, 0.55, 0.0009)

    def potato(seed, s):
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; me = o.data; bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=22, use_grid_fill=True); r = random.Random(seed); cut = [Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized() for _ in range(3)]
        dim = Vector((r.uniform(0.85, 1.35), r.uniform(0.8, 1.05), r.uniform(0.65, 0.95))) * s; off = Vector((seed * 1.7, seed * 0.9, 3)); br = []
        for v in bm.verts:
            p = v.co * 2; L8 = (abs(p.x) ** 7 + abs(p.y) ** 7 + abs(p.z) ** 7) ** (1 / 7); p = p / L8
            edge = max(0, p.length - 1.0) / 0.62
            for c in cut:                                       # knife cuts make wedges, not dice
                d = p.dot(c) - 0.92
                if d > 0: p -= c * d * 0.9; edge = max(edge, 0.25 + 0.5 * math.exp(-d * 9))
            p = Vector((p.x * dim.x, p.y * dim.y, p.z * dim.z)) / 2; q = p * 1000
            p += p.normalized() * (0.0009 * noise.noise(q * 0.16 + off) + 0.0005 * noise.noise(q * 0.5 + off)); v.co = p
            br.append(min(1, max(0, 0.34 + 0.62 * edge + 0.75 * noise.noise(q * 0.13 + off * 2) + 0.45 * noise.noise(q * 0.5 + off))))
        bm.to_mesh(me); bm.free(); me.attributes.new('brown', 'FLOAT', 'POINT').data.foreach_set('value', br); add(o, fried); return o
    # let them fall on the plate
    pw = bpy.ops.rigidbody.world_add(); scene.rigidbody_world.point_cache.frame_end = 200; scene.rigidbody_world.substeps_per_frame = 20
    def body(o, kind, shape, mg=0.0004):
        bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(); b = o.rigid_body; b.type, b.collision_shape, b.use_margin, b.collision_margin, b.friction = kind, shape, True, mg, 0.9; return b
    bowl = lathe('catch', [(0, 0.0085), (0.069, 0.009), (0.078, 0.0115), (0.110, 0.045), (0.125, 0.3)], ceramic, None, 64); body(bowl, 'PASSIVE', 'MESH'); bowl.hide_render = True
    spuds = []
    for i in range(74):
        o = potato(i, random.uniform(0.0145, 0.0225)); t, rr = random.uniform(0, 6.28), 0.050 * math.sqrt(random.random())
        o.location = (rr * math.cos(t), rr * math.sin(t), 0.035 + 0.009 * (i // 2)); o.rotation_euler = [random.uniform(0, 6.28) for _ in range(3)]; spuds.append(o)
        b = body(o, 'ACTIVE', 'CONVEX_HULL'); b.mass, b.linear_damping, b.angular_damping = 0.02, 0.3, 0.5
    for f in range(1, 201): scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ms = [(o, o.evaluated_get(dg).matrix_world.copy()) for o in spuds]
    bpy.ops.rigidbody.world_remove()
    for o, m_ in ms: o.matrix_world = m_
    bpy.data.objects.remove(bowl); scene.frame_set(1); bpy.context.view_layer.update()
    from mathutils.bvhtree import BVHTree
    V, Fc = [], []
    for o in spuds:
        k0 = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; Fc += [tuple(k0 + i for i in p.vertices) for p in o.data.polygons]
    tree = BVHTree.FromPolygons(V, Fc)
    def H(x, y):
        h = tree.ray_cast(Vector((x, y, 0.4)), Vector((0, 0, -1))); return h[0].z if h[0] else 0.012
    # egg halves: rounded back, a wet cut face with a jammy middle
    yj = mat('jammy yolk', (0.9, 0.4, 0.02), 0.14, **{'Subsurface Weight': 0.3, 'Subsurface Scale': 0.004, 'Coat Weight': 0.6, 'Coat Roughness': 0.05})
    ramp_by(yj, attr(yj, 'r'), [(0.0, (0.84, 0.17, 0.004)), (0.50, (0.88, 0.23, 0.006)), (0.82, (0.92, 0.38, 0.022)), (1.0, (0.94, 0.55, 0.11))]); bumpy(yj, 'ShaderNodeTexNoise', 200, 0.12, 0.0008)
    def half(x, y, rot, tilt, seed):
        Lh, Wd = 0.0272, 0.0205; wid = lambda t: Wd * math.sqrt(max(0, 1 - t * t)) * (1 - 0.13 * t)      # t along the egg
        n1, n2 = 96, 30; pts, fs = [], []; sh = Vector((seed * 3.1, 0, 0))
        out = [(Lh * math.cos(math.tau * i / n1), (1 if i <= n1 / 2 else -1) * wid(math.cos(math.tau * i / n1))) for i in range(n1)]
        face, fy, rs_ = [], [], []
        for j in range(n2 + 1):                                 # the back
            b = math.pi / 2 * j / n2
            for px, py in out: pts.append((px * math.cos(b), py * math.cos(b), -Wd * 0.97 * math.sin(b)))
            if j:
                for i in range(n1): q = (j - 1) * n1; fs.append((q + i, q + n1 + i, q + n1 + (i + 1) % n1, q + (i + 1) % n1))
        base = len(pts); yx, yr = -0.0016, 0.0138
        for j in range(n2 + 1):                                 # the cut face, softly rounded at the rim
            s_ = 1 - j / n2
            for px, py in out:
                fx, fy_ = px * s_, py * s_; pts.append((fx, fy_, (0.0011 * (1 - s_ ** 10)) + 0.00022 * noise.noise(Vector((fx, fy_, 0)) * 260 + sh)))
            if j:
                for i in range(n1): q = base + (j - 1) * n1; fs.append((q + i, q + (i + 1) % n1, q + n1 + (i + 1) % n1, q + n1 + i))
        g = group((x, y, 0), (tilt[0], tilt[1], rot)); g.rotation_mode = 'ZXY'; mesh('egg half', pts, fs, whitem, g, 75)
        pts, fs, rv = [], [], []
        for j in range(25):
            s_ = j / 24
            for i in range(80):
                a = math.tau * i / 80; w = 1 + 0.035 * noise.noise(Vector((math.cos(a) * 1.5, math.sin(a) * 1.5, seed))); r_ = yr * s_ * w
                px, py = yx + r_ * math.cos(a), r_ * math.sin(a) * 0.98
                pts.append((px, py, 0.0011 + 0.0009 * (1 - s_ ** 6) - 0.0007 * math.exp(-(s_ / 0.5) ** 2) + 0.00025 * noise.noise(Vector((px, py, seed)) * 330) - (0.0006 if j == 24 else 0))); rv.append(s_)
            if j:
                for i in range(80): q = (j - 1) * 80; fs.append((q + i, q + 80 + i, q + 80 + (i + 1) % 80, q + (i + 1) % 80))
        me = bpy.data.meshes.new('yolk'); me.from_pydata(pts, [], fs); me.attributes.new('r', 'FLOAT', 'POINT').data.foreach_set('value', rv); yo = bpy.data.objects.new('yolk', me); scene.collection.objects.link(yo); yo.parent = g; add(yo, yj)
        zs = [H(x + dx, y + dy) for dx in (-0.012, 0, 0.012) for dy in (-0.010, 0, 0.010)]; g.location.z = sorted(zs)[5] + 0.0125; return g
    eggs = [half(-0.034, 0.020, 0.5, (0.32, -0.16), 1), half(0.014, 0.034, -0.5, (0.22, 0.12), 2), half(-0.008, -0.022, 2.8, (0.42, 0.10), 3), half(0.042, -0.006, 1.1, (0.34, 0.22), 4)]
    near = lambda x, y, d: any(math.hypot(x - g.location.x, y - g.location.y) < d for g in eggs)
    oni = mat('onion', (0.62, 0.30, 0.075), 0.34, **{'Transmission Weight': 0.2, 'Subsurface Weight': 0.25, 'Subsurface Scale': 0.003, 'Coat Weight': 0.3, 'Coat Roughness': 0.15})
    diced(75, 0.076, H, oni, lambda x, y: near(x, y, 0.021), 0.0006)
    bpy.context.view_layer.update(); V2, F2 = list(V), list(Fc)
    for o in list(scene.objects):
        if o.name.startswith(('egg half', 'yolk')): k0 = len(V2); V2 += [o.matrix_world @ v.co for v in o.data.vertices]; F2 += [tuple(k0 + i for i in p.vertices) for p in o.data.polygons]
    t2 = BVHTree.FromPolygons(V2, F2)
    def top():
        rr, t = 0.07 * math.sqrt(random.random()), random.uniform(0, 6.28); x, y = rr * math.cos(t), rr * math.sin(t); h = t2.ray_cast(Vector((x, y, 0.4)), Vector((0, 0, -1))); return x, y, h[0].z if h[0] else 0.012
    chopped(130, 0.074, lambda x, y: (t2.ray_cast(Vector((x, y, 0.4)), Vector((0, 0, -1)))[0] or Vector((0, 0, 0.012))).z)
    specks(190, top, pepper, 0.00025, 0.0007); specks(50, top, flake, 0.0003, 0.0008); specks(90, top, salt, 0.0002, 0.0006)
    tgt = (0, 0.002, 0.032)

area((-0.60, 0.42, 0.50), (0, 0, 0), 22, 0.22, (1, 0.90, 0.76)); area((0.7, -0.2, 0.7), (0, 0, 0), 2.2, 0.9, (0.88, 0.94, 1)); world((0.75, 0.82, 0.9), 0.22)
cam = camera(85); cam.location = (0.0, -0.40, 0.56) if DISH == 0 else (0.0, -0.50, 0.47); look(cam, tgt); cam.data.sensor_fit = 'HORIZONTAL'
cam.data.lens = 85 if DISH == 0 else 88; cam.data.sensor_width = 24
cam.data.dof.use_dof, cam.data.dof.aperture_fstop, cam.data.dof.focus_distance = True, 4.0, (cam.location - Vector(tgt)).length - 0.008
scene.view_settings.exposure = 0.25 if DISH == 0 else 0.20
run(lambda f: None)
