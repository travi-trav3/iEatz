# C2 The egg carton. "You only know one way to cook an egg."
# Structure: a countdown. One carton empties two eggs at a time while the camera sinks from above to lid level.
# Three pairs are scrambled. The next two pairs each leave a recipe card in the lid. The last two eggs stay, one stamped.
from bkit import *
import numpy as np

P1, P2, P3, P4, P5 = -40, 34, 55, 130, 192               # the pairs leave; the first is already gone when the film opens
L1, L2, L3, C1, C2 = P1 + 9, P2 + 9, P3 + 9, P4 + 12, P5 + 13      # labels and cards land
OFF = 120                                                  # the three labels are swept off before the recipes come, so none sits under a dish
P = 0.0485; TOP = 0.037; random.seed(12)


def grid(name, X, Y, Z, material, parent=None, keep=None):
    r, c = Z.shape; idx = np.arange(r * c).reshape(r, c); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    if keep is not None: q = q[keep.reshape(-1)[q].all(1)]
    me = bpy.data.meshes.new(name); me.vertices.add(r * c); me.vertices.foreach_set('co', np.stack([X, Y, Z], -1).astype('f4').ravel())
    me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype('i4')); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i4'))
    me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); me.materials.append(material)
    o = bpy.data.objects.new(name, me); scene.collection.objects.link(o); o.parent = parent; return o


def relief(shape, waves, step, seed):
    """Random relief, waves = [(wavelength m, height)], for a grid of `step` metres."""
    r = np.random.RandomState(seed); k = np.hypot(np.fft.fftfreq(shape[0], step)[:, None], np.fft.fftfreq(shape[1], step)[None]); out = np.zeros(shape)
    for wl, h in waves:
        g = np.fft.ifft2(np.fft.fft2(r.randn(*shape)) * np.exp(-((k * wl - 1) / 0.5) ** 2)).real; out += h * g / g.std()
    return out


# ---- the counter and the wall ----
paint = smudged(bumpy(mottled(mat('painted wood', (0.05, 0.11, 0.08), 0.38), (0.036, 0.088, 0.064), (0.056, 0.118, 0.088), 7), 'ShaderNodeTexNoise', 45, 0.10, 0.0012), 0.26, 0.50, 9)
for k in range(-4, 12):
    box('board', (2.6, 0.1185, 0.03), (0, k * 0.12, -0.0151 + random.uniform(-0.0003, 0.0003)), paint, 0.0018)
wallm = bumpy(mottled(mat('plaster', (0.20, 0.27, 0.215), 0.85), (0.175, 0.24, 0.19), (0.225, 0.295, 0.235), 3), 'ShaderNodeTexNoise', 30, 0.25, 0.003)
box('wall', (3.4, 0.02, 2.4), (0, 1.42, 1.0), wallm, 0)
maple = mottled(mat('maple', (0.5, 0.31, 0.15), 0.5), (0.40, 0.23, 0.10), (0.56, 0.36, 0.18), 12)
b1 = box('cutting board', (0.34, 0.022, 0.46), (0, 0, 0), maple, 0.01); b1.location, b1.rotation_euler = (-0.44, 1.33, 0.228), (math.radians(-8), 0, 0)
lathe('crock', [(0, 0), (0.060, 0), (0.068, 0.01), (0.070, 0.15), (0.066, 0.152), (0.062, 0.02), (0, 0.02)], ceramic, None).location = (0.40, 1.15, 0)
for i, (a, b, l) in enumerate([(-0.10, 0.05, 0.27), (0.13, -0.04, 0.30), (0.02, 0.12, 0.25)]):
    sp = lathe('spoon', [(0, 0), (0.006, 0), (0.0055, l - 0.05), (0.018, l - 0.02), (0.020, l + 0.01), (0.012, l + 0.03), (0, l + 0.034)], maple, None, 32); sp.location, sp.rotation_euler = (0.40 + 0.02 * (i - 1), 1.15, 0.025), (b, a, 0)

# ---- the carton: pressed pulp, four across and three deep ----
step = 0.0006; hx, hy = 2 * P + 0.0095, 1.5 * P + 0.0095
ax, ay = np.arange(-hx, hx + step / 2, step), np.arange(-hy, hy + step / 2, step); X, Y = np.meshgrid(ax, ay)
cx = (np.clip(np.floor(X / P), -2, 1) + 0.5) * P; cy = np.clip(np.round(Y / P), -1, 1) * P
d = np.hypot(X - cx, Y - cy); Z = np.minimum(0.0065 + 0.0285 * np.clip((d - 0.006) / 0.0185, 0, None) ** 1.9, 0.0345)
gx, gy = np.clip(np.round(X / P), -1, 1) * P, np.where(Y > 0, 0.5, -0.5) * P
dp = np.hypot(X - gx, Y - gy); post = 0.0585 - np.clip(dp - 0.0045, 0, None) * 1.9; post = np.where(dp < 0.0045, 0.0585 - 0.10 * dp, post)
Z = np.logaddexp(Z * 900, post * 900) / 900                                  # posts rise out of the meeting points
b_ = np.maximum(np.abs(X) - 2 * P, np.abs(Y) - 1.5 * P); rim = np.clip((b_ + 0.003) / 0.005, 0, 1); rim = rim * rim * (3 - 2 * rim); Z = Z * (1 - rim) + TOP * rim
Z += relief(Z.shape, [(0.014, 0.00032), (0.004, 0.00020), (0.0018, 0.00012)], step, 2)
rc = 0.016; qx, qy = np.abs(X) - (hx - rc), np.abs(Y) - (hy - rc); keep = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) <= rc
n_, l_ = pulp.node_tree.nodes, pulp.node_tree.links
for e, c in zip([n for n in n_ if n.type == 'VALTORGB'][0].color_ramp.elements, [(0.35, 0.335, 0.30), (0.45, 0.43, 0.39)]): e.color = (*c, 1)
carton_o = grid('tray', X, Y, Z, pulp, None, keep); carton_o.modifiers.new('thick', 'SOLIDIFY').thickness = 0.0016


def outline(x_, y_, r, n=24):
    pts = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1): a = math.radians(a0 + 90 * i / n); pts.append((sx * (x_ - r) + r * math.cos(a), sy * (y_ - r) + r * math.sin(a)))
    return pts


rings = [(0.0, TOP), (-0.0022, TOP - 0.001), (-0.0030, TOP - 0.004), (-0.0095, 0.012), (-0.0115, 0.004), (-0.014, 0.0005)]; pts, fs = [], []
for j, (o_, z) in enumerate(rings):
    ring = outline(hx + o_, hy + o_, rc); N = len(ring); pts += [(x, y, z + 0.0005 * noise.noise(Vector((x * 90, y * 90, z * 90)))) for x, y in ring]
    if j: fs += [((j - 1) * N + i, (j - 1) * N + (i + 1) % N, j * N + (i + 1) % N, j * N + i) for i in range(N)]
mesh('skirt', pts, fs, pulp, None, 50)
# the lid stands open behind it, leaning back a little
LEAN = 11; LH = 2 * hy + 0.002; lid_g = group((0, hy + 0.001, TOP - 0.001), (math.radians(90 - LEAN), 0, 0))
ly = np.arange(0, LH + step / 2, step); U, V = np.meshgrid(ax, ly); m_ = np.minimum(hx - np.abs(U), np.minimum(V, LH - V))
deep = np.clip((m_ - 0.004) / 0.014, 0, 1); deep = deep * deep * (3 - 2 * deep); W = -0.030 * deep
for k in (-1.5, -0.5, 0.5, 1.5):                                               # pressed ribs
    W += 0.0025 * deep * np.exp(-((U - k * P) / 0.006) ** 2)
W += relief(W.shape, [(0.02, 0.00035), (0.004, 0.00020), (0.0018, 0.00012)], step, 5)
qx, qy = np.abs(U) - (hx - rc), np.abs(V - LH / 2) - (LH / 2 - rc); keep = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) <= rc
grid('lid', U, V, W, pulp, lid_g, keep).modifiers.new('thick', 'SOLIDIFY').thickness = 0.0016

# ---- twelve brown eggs ----
def shell(k, stamp=False):
    c = [(0.50, 0.255, 0.135), (0.56, 0.31, 0.175), (0.45, 0.215, 0.11), (0.60, 0.35, 0.21)][k % 4]
    m = mat(f'shell{k}', c, 0.46, **{'Subsurface Weight': 0.12, 'Subsurface Scale': 0.004, 'Specular IOR Level': 0.35}); mottled(m, tuple(v * 0.90 for v in c), tuple(min(1, v * 1.08) for v in c), 60 + 7 * k)
    n, l = m.node_tree.nodes, m.node_tree.links; bs = n['Principled BSDF']
    sp, mr = texture(m, 'ShaderNodeTexNoise', 520 + 30 * k), n.new('ShaderNodeMapRange'); l.new(sp.outputs[0], mr.inputs['Value']); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = 0.66, 0.74; mr.inputs['To Max'].default_value = 0.55
    mx = n.new('ShaderNodeMixRGB'); l.new(mr.outputs[0], mx.inputs[0]); l.new(bs.inputs['Base Color'].links[0].from_socket, mx.inputs[1]); mx.inputs[2].default_value = (0.20, 0.075, 0.03, 1); l.new(mx.outputs[0], bs.inputs['Base Color'])
    bumpy(m, 'ShaderNodeTexNoise', 900, 0.10, 0.0004)
    if stamp:                                                                 # green ink, pressed on from the front and above
        mp = n.new('ShaderNodeMapping'); mp.vector_type = 'TEXTURE'; S_ = 0.0300; mp.inputs['Location'].default_value = (0, -0.0095, 0.0168); mp.inputs['Rotation'].default_value = (math.radians(62), 0, 0); mp.inputs['Scale'].default_value = (S_, S_, S_)
        l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector']); ad = n.new('ShaderNodeVectorMath'); ad.inputs[1].default_value = (0.5, 0.5, 0); l.new(mp.outputs[0], ad.inputs[0])
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(PRINTS, 'c2-stamp.png')); t.extension = 'EXTEND'; l.new(ad.outputs[0], t.inputs['Vector'])
        sep = n.new('ShaderNodeSeparateXYZ'); l.new(mp.outputs[0], sep.inputs[0]); fr = n.new('ShaderNodeMath'); fr.operation = 'GREATER_THAN'; fr.inputs[1].default_value = -0.45; l.new(sep.outputs[2], fr.inputs[0])
        inv = n.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1; l.new(t.outputs['Color'], inv.inputs[1]); w = n.new('ShaderNodeMath'); w.operation = 'MULTIPLY'; l.new(inv.outputs[0], w.inputs[0]); l.new(fr.outputs[0], w.inputs[1])
        patch = n.new('ShaderNodeMapRange'); l.new(texture(m, 'ShaderNodeTexNoise', 420).outputs[0], patch.inputs['Value']); patch.inputs['From Min'].default_value, patch.inputs['From Max'].default_value, patch.inputs['To Min'].default_value, patch.inputs['To Max'].default_value = 0.3, 0.5, 0.72, 0.95
        w2 = n.new('ShaderNodeMath'); w2.operation = 'MULTIPLY'; l.new(w.outputs[0], w2.inputs[0]); l.new(patch.outputs[0], w2.inputs[1])
        m2 = n.new('ShaderNodeMixRGB'); l.new(w2.outputs[0], m2.inputs[0]); l.new(mx.outputs[0], m2.inputs[1]); m2.inputs[2].default_value = (0.008, 0.105, 0.040, 1); l.new(m2.outputs[0], bs.inputs['Base Color'])
    return m


def egg(k, stamp=False):
    s = 1 + 0.02 * math.sin(k * 2.3); prof = []
    for i in range(65):
        a = math.pi * i / 64; z = -math.cos(a) * 0.0282 * s; r = 0.0216 * s * math.sin(a) * (1 + 0.115 * math.cos(a) * -1)        # the big end is up
        prof.append((max(0, r), z + 0.0355))
    o = lathe('egg', [(r, z - 0.0355) for r, z in prof], shell(k, stamp), None, 96, None, None); o.rotation_mode = 'XYZ'; return o


col = lambda c: (c - 1.5) * P
PAIRS = dict(FL=[(0, -1), (1, -1)], ML=[(0, 0), (1, 0)], MR=[(2, 0), (3, 0)], BL=[(0, 1), (1, 1)], BR=[(2, 1), (3, 1)], FR=[(2, -1), (3, -1)])
eggs, k = {}, 0
for key, cells in PAIRS.items():
    for i, (c, r) in enumerate(cells):
        o = egg(k, key == 'FR' and i == 0); tilt = (0.0, 0.0, 0.0) if key == 'FR' else (random.uniform(-0.10, 0.10), random.uniform(-0.10, 0.10), random.uniform(0, 6))
        eggs.setdefault(key, []).append((o, Vector((col(c), r * P, 0.0365)), tilt)); k += 1
LEAVE = dict(FL=P1, ML=P2, MR=P3, BL=P4, BR=P5)

# ---- labels and cards ----
tape = picture('tape label', 'c2-label.png', 0.7); labels = []
LROT = (0.05, -0.05, 0.035)
for (x, y), at, rz, z, tip in (((-P, -P), L1, 0.05, 0.0475, 24), ((-P, -0.004), L2, -0.05, 0.0550, 30), ((P, -0.004), L3, 0.035, 0.0550, 30)):        # propped on the posts so the whole word shows
    g = group((x, y, z), (0, 0, rz)); s = sheet('label', 0.0880, 0.0264, tape, g, lambda u, v: 0.0012 * (2 * u - 1) ** 2, thick=0.0003); s.rotation_euler = (math.radians(-90 + tip), 0, 0); labels.append((g, s, at, Vector(g.location)))
cards = []
for x, f_, at, rz in ((-0.0468, 'c2-card-tomato.png', C1, 0.018), (0.0478, 'c2-card-potato.png', C2, -0.014)):
    g = group((0, 0, 0), (0, 0, rz)); g.parent = lid_g; s = sheet('card', 0.0905, 0.0905 * 1.414, picture(f_, f_, 0.75, 0.0), g, lambda u, v: 0.0022 * (2 * u - 1) ** 2, thick=0.0005)
    s.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.2; s.rotation_euler = (math.radians(-90), 0, 0); cards.append((g, s, at, Vector((x, 0.0135 + 0.0905 * 1.414 / 2, -0.0115))))

# ---- what else is in the kitchen: canned tomatoes, an onion, potatoes, parsley ----
steel = smudged(mat('tin', (0.62, 0.61, 0.58), 0.25, **{'Metallic': 1.0}), 0.20, 0.38, 40)
g = group((-0.092, -0.200, 0), (0, 0, 0.45)); R_ = 0.0365; H_ = 0.108
lathe('can', [(0, 0.001), (R_ - 0.001, 0), (R_ + 0.001, 0.002), (R_, 0.005), (R_, H_ - 0.005), (R_ + 0.0012, H_ - 0.002), (R_ + 0.0005, H_), (R_ - 0.0015, H_), (R_ - 0.0025, H_ - 0.0035), (R_ - 0.010, H_ - 0.0035), (R_ - 0.011, H_ - 0.0027), (R_ - 0.016, H_ - 0.0027), (R_ - 0.017, H_ - 0.0035), (0, H_ - 0.0035)], steel, g, 128, None, 30)
redl = mat('can label', (0.42, 0.030, 0.015), 0.45); cream = mat('can cream', (0.80, 0.72, 0.55), 0.5)
wrap_label(g, R_, 0.008, H_ - 0.008, redl, math.pi, 0.0003); wrap_label(g, R_, 0.036, 0.074, cream, math.pi, 0.0005)
text('TOMATOES', 0.0135, redl, g, (0, 0, 0.055), ROUNDED, wrap=R_ + 0.0006)
skin = mat('onion skin', (0.5, 0.24, 0.07), 0.52, **{'Coat Weight': 0.05, 'Coat Roughness': 0.3}); n, l = skin.node_tree.nodes, skin.node_tree.links
at_ = n.new('ShaderNodeAttribute'); at_.attribute_name = 'streak'; rp = n.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color, rp.color_ramp.elements[1].color = (0.27, 0.085, 0.020, 1), (0.66, 0.37, 0.13, 1); l.new(at_.outputs['Fac'], rp.inputs[0]); l.new(rp.outputs[0], n['Principled BSDF'].inputs['Base Color'])


def onion(loc, rot, R, seed):
    prof = [(0, -0.92)] + [(math.sin(math.pi * (0.03 + 0.97 * i / 70)) ** 0.85, -0.90 * math.cos(math.pi * (0.03 + 0.97 * i / 70))) for i in range(64)] + [(0.14, 0.96), (0.085, 1.04), (0.075, 1.12), (0.095, 1.19), (0.05, 1.20), (0, 1.17)]
    sh = lambda p, a: p * (1 + 0.012 * noise.noise(Vector((math.cos(a) * 5, math.sin(a) * 5, seed))) + 0.02 * noise.noise(Vector((math.cos(a) * 1.4, math.sin(a) * 1.4, p.z * 20 + seed))))
    gg = group(loc, rot); o = lathe('onion', [(r * R, z * R) for r, z in prof], skin, gg, 160, sh, 60); v_ = []
    for v in o.data.vertices: a = math.atan2(v.co.y, v.co.x); v_.append(min(1, max(0, 0.5 + 0.75 * noise.noise(Vector((math.cos(a) * 19, math.sin(a) * 19, v.co.z * 6 + seed))) + 0.4 * noise.noise(Vector((math.cos(a) * 2, math.sin(a) * 2, v.co.z * 30 + seed))))))
    o.data.attributes.new('streak', 'FLOAT', 'POINT').data.foreach_set('value', v_); bpy.context.view_layer.update(); settle(gg, o, 0); return gg


onion((-0.019, -0.206, 0), (0.22, 0.20, 0.4), 0.0355, 2)
spud = bumpy(mottled(mat('potato skin', (0.5, 0.33, 0.17), 0.72), (0.33, 0.190, 0.088), (0.48, 0.305, 0.155), 95), 'ShaderNodeTexNoise', 260, 0.5, 0.0012)


n, l = spud.node_tree.nodes, spud.node_tree.links; pb = n['Principled BSDF']; prev = pb.inputs['Base Color'].links[0].from_socket
for sc_, lo_, hi_, amt, c_ in ((330, 0.62, 0.70, 0.75, (0.13, 0.065, 0.028)), (38, 0.50, 0.72, 0.55, (0.24, 0.135, 0.062)), (900, 0.56, 0.72, 0.35, (0.62, 0.45, 0.27))):
    tx, mr, mx = texture(spud, 'ShaderNodeTexNoise', sc_), n.new('ShaderNodeMapRange'), n.new('ShaderNodeMixRGB'); tx.inputs['Detail'].default_value = 6
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value, mr.inputs['To Max'].default_value = lo_, hi_, amt
    l.new(tx.outputs[0], mr.inputs['Value']); l.new(mr.outputs[0], mx.inputs[0]); l.new(prev, mx.inputs[1]); mx.inputs[2].default_value = (*c_, 1); prev = mx.outputs[0]
l.new(prev, pb.inputs['Base Color'])


def potato(loc, rot, size, seed):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=64, radius=1); o = bpy.context.object; sv = Vector((seed * 3.3, 1, 2)); eyes = [Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized() for _ in range(11)]
    for v in o.data.vertices:
        p = v.co.copy(); k_ = 1 + 0.14 * noise.noise(p * 1.1 + sv) + 0.045 * noise.noise(p * 2.8 + sv) - sum(0.045 * math.exp(-((p - e).length / 0.085) ** 2) for e in eyes)
        v.co = Vector((p.x * size[0], p.y * size[1], p.z * size[2])) * k_
    add(o, spud); gg = group(loc, rot); o.parent = gg; settle(gg, o, 0)


potato((0.052, -0.203, 0), (0.1, 0.1, 0.5), (0.042, 0.030, 0.026), 1); potato((0.114, -0.216, 0), (0.0, 0.2, -0.7), (0.040, 0.031, 0.027), 2); potato((0.044, -0.262, 0), (0.2, 0.0, -0.2), (0.044, 0.030, 0.027), 3)
herb = mottled(mat('parsley', (0.05, 0.16, 0.02), 0.62, **{'Subsurface Weight': 0.2, 'Subsurface Scale': 0.002}), (0.020, 0.080, 0.010), (0.095, 0.215, 0.030), 110)


def parsley(c, nrm, s, seed):
    pts, fs = [(0, 0, 0)], []; N, R = 54, 5
    for j in range(1, R + 1):
        for i in range(N):
            a = math.tau * i / N; t = a - math.pi / 2; e_ = (j / R) ** 2; ca = Vector((math.cos(a), math.sin(a), seed * 0.37)); q = j / R * (0.80 + 0.75 * noise.noise(ca * 1.9) + 0.16 * math.sin(13 * a + seed) + 0.25 * noise.noise(ca * 5))
            pts.append((q * math.cos(a) * s, q * math.sin(a) * s, s * e_ * (0.95 * noise.noise(ca * 3.1 + Vector((7, 0, 0))) + 0.50 * math.sin(7 * a + seed + 3 * noise.noise(ca)) + 0.2))); k_ = (i + 1) % N; b = 1 + (j - 1) * N
            fs.append((0, b + i, b + k_) if j == 1 else (b - N + i, b + i, b + k_, b - N + k_))
    o = mesh('parsley', pts, fs, herb); o.location = c; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = nrm.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), seed * 1.3)


for i in range(26):                                                          # a small bunch lying on the counter
    a, L = random.uniform(-0.35, 0.35) + 3.14, random.uniform(0.055, 0.085); base = Vector((0.112, -0.140, 0.004 + 0.006 * random.random())); tip = base + Vector((math.cos(a) * L, math.sin(a) * L * 0.55, random.uniform(0.0, 0.010)))
    pts, fs = [], []
    for j in range(9):
        t = j / 8; c = base.lerp(tip, t) + Vector((0, 0, 0.006 * math.sin(math.pi * t)))
        for q in range(6): b = math.tau * q / 6; pts.append(c + Vector((0, math.cos(b), math.sin(b))) * 0.0009); 
        if j: fs += [((j - 1) * 6 + q, (j - 1) * 6 + (q + 1) % 6, j * 6 + (q + 1) % 6, j * 6 + q) for q in range(6)]
    mesh('stem', pts, fs, stem_green)
    for s_ in range(17): parsley(tip + Vector((random.gauss(0, 0.009), random.gauss(0, 0.008), random.uniform(0, 0.014))), Vector((random.gauss(0, 0.8), random.gauss(-0.2, 0.8), 0.8)), random.uniform(0.0034, 0.0068), i * 17 + s_)

# ---- light: a window on the left, morning ----
area((-0.95, -0.42, 0.80), (0, 0.04, 0.08), 27, 0.34, (1, 0.91, 0.78)); area((-0.6, 0.9, 0.9), (0, 0, 0.05), 7, 0.4, (1, 0.92, 0.80)); area((0.9, -1.1, 1.0), (0, 0, 0.08), 8, 1.3, (0.86, 0.93, 1)); area((0.25, -1.3, 0.35), (0.03, 0, 0.0), 2.6, 0.6, (1, 0.96, 0.90)); area((-0.5, 0.95, 1.2), (-0.1, 1.42, 0.5), 5, 0.3, (1, 0.88, 0.70))
world((0.62, 0.74, 0.80), 0.28); scene.view_settings.exposure = 0.05
FILL = area((0.10, -0.50, 0.07), (0.04, -0.08, 0.02), 1, 0.30, (1, 0.95, 0.88))        # a low front light, brought up for the last line on the carton
FRONT = [o for o in scene.objects if o.name.split('.')[0] in ('can', 'label', 'TOMATOES', 'onion', 'Sphere') and o.parent and o.parent.location.y < -0.15 or o.name.split('.')[0] in ('parsley', 'stem')]
cam = camera(50); cam.data.dof.use_dof = True

# elevation (deg), distance, target, f-stop. The camera only ever sinks until the last push.
KEYS = [(0, 62, 1.03, (0, 0.006, 0.046), 9), (P2 - 1, 62, 1.03, (0, 0.006, 0.046), 9), (L2 + 5, 54, 1.03, (0, 0.006, 0.050), 9), (P3, 53, 1.03, (0, 0.006, 0.050), 9),
        (L3 + 5, 47, 1.03, (0, 0.006, 0.055), 9), (86, 46, 1.03, (0, 0.006, 0.055), 8), (P4 - 2, 37, 1.01, (0, 0.012, 0.066), 7), (C1 + 8, 11, 0.56, (-0.0468, 0.090, 0.133), 7), (P5 - 2, 10.5, 0.545, (-0.0468, 0.090, 0.133), 7),
        (C2 + 5, 10.5, 0.545, (0.0478, 0.090, 0.133), 7), (254, 10.5, 0.535, (0.0478, 0.090, 0.133), 7), (278, 19, 0.50, (0.0400, -0.050, 0.047), 5), (317, 19, 0.485, (0.0400, -0.050, 0.047), 5)]


def camera_at(f):
    f = min(max(f, KEYS[0][0]), KEYS[-1][0])
    for a, b in zip(KEYS, KEYS[1:]):
        if f <= b[0]: k = smooth((f - a[0]) / (b[0] - a[0])); break
    mixv = lambda p, q: p + (q - p) * k
    el, di, tg, fs_ = math.radians(mixv(a[1], b[1])), mixv(a[2], b[2]), Vector(a[3]).lerp(Vector(b[3]), k), mixv(a[4], b[4])
    cam.location = tg + Vector((0, -math.cos(el), math.sin(el))) * di; look(cam, tg)
    cam.data.dof.aperture_fstop = fs_; foc = Vector((tg.x, -P, 0.05)) if f > 270 else tg
    if 254 < f <= 270: foc = tg.lerp(Vector((tg.x, -P, 0.05)), smooth((f - 254) / 16))
    cam.data.dof.focus_distance = (foc - cam.location).dot((tg - cam.location).normalized())


def state(f):
    camera_at(f); FILL.data.energy = 1.1 * smooth((f - 256) / 22)
    for o in FRONT: o.hide_render = f > 165                                    # out of frame by then; they would only crowd the last shot
    for key, lst in eggs.items():
        for i, (o, home, tilt) in enumerate(lst):
            t = (f - LEAVE[key] - i * 1.2) / 24 if key in LEAVE else -1; o.location, o.rotation_euler = home, tilt
            if t > 0:
                up = min(t, 0.5)
                if key in ('BL', 'BR'): o.location = home + Vector((0, -0.10 * up, 0.55 * up + 5.2 * up * up))                       # straight up, past the lens
                else: o.location = home + Vector((0, -6.5 * max(0, up - 0.05) ** 2 * 1.3, min(0.09, 1.1 * up)))                       # hop out and away toward the viewer
                o.rotation_euler = (tilt[0] + 5 * up, tilt[1] + (2 if i else -2) * up, tilt[2])
            o.hide_render = t > 0.48
    for i, (g, s, at, home) in enumerate(labels):
        k = min(1, max(0, (f - at + 7) / 7)); side = 1 if home.x > 0 else -1; t = max(0, f - OFF - 2.5 * i) / 24; s.hide_render = f < at - 7 or t > 0.5; g.location = home + Vector((side * 0.30 * (1 - k) ** 1.5, 0, 0.045 * (1 - k ** 3))) + Vector((0.25 * t, -7.5 * t * t, min(0.10, 0.9 * t)))
        g.rotation_euler = (3.0 * t, 1.5 * t, LROT[i])
    for g, s, at, home in cards:
        k = min(1, max(0, (f - at + 7) / 7)); s.hide_render = f < at - 7; drop = 0.16 * (1 - k ** 1.7); t = max(0, f - at) / 24
        g.location = home + Vector((0, drop + 0.004 * math.exp(-t * 14) * abs(math.sin(t * 30)), 0.019 * smooth(drop / 0.022)))                          # in front of the lid's rim until it is below it


MOVING = [o for l_ in eggs.values() for o, _, _ in l_] + [g for g, *_ in labels] + [g for g, *_ in cards] + [cam]
scene.render.motion_blur_shutter = 0.5


def pose(f):
    for o in MOVING: o.animation_data_clear()
    for g_ in (f - 1, f + 1, f):
        state(g_)
        for o in MOVING: o.keyframe_insert('location', frame=g_); o.keyframe_insert('rotation_euler', frame=g_)
    scene.frame_set(f); scene.render.use_motion_blur = f >= P1


if os.environ.get('BK_TRACK'):                                               # where the lid and the carton's front sit in frame, for the type laid on them
    import json
    from bpy_extras.object_utils import world_to_camera_view as wcv
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1920; bpy.context.view_layer.update(); ml = lid_g.matrix_world.copy(); out = {'lid': [], 'front': []}
    for f in range(318):
        camera_at(f); bpy.context.view_layer.update()
        for k_, q in (('lid', [ml @ Vector((x, y, -0.029)) for x, y in ((-0.088, 0.150), (0.088, 0.150), (0.088, 0.018), (-0.088, 0.018))]), ('front', [Vector((x, -(hy + o_), z)) for x, o_, z in ((-0.088, -0.0036, 0.0335), (0.088, -0.0036, 0.0335), (0.088, -0.0112, 0.0055), (-0.088, -0.0112, 0.0055))])):
            out[k_].append([[round(v.x * 1080, 2), round((1 - v.y) * 1920, 2)] for v in (wcv(scene, cam, c) for c in q)])
    json.dump(out, open(os.environ['BK_TRACK'], 'w')); print('track written', out['lid'][0], out['front'][-1]); sys.stdout.flush(); os._exit(0)
run(pose)
