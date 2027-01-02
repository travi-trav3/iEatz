# C3 The couch, the middle of the film (revised Jan 2 2027): somebody looked. The kitchen counter from straight above.
# Six raw things land as they are typed, then each step of the recipe happens to them, in place. The camera never moves.
# The type and the recipe sheet are laid over in the edit (src/Couch.jsx). Frames are numbered 1000 + k.
from c3_apple import *
LAND = [3, 11, 19, 27, 35, 43]                                                # tortillas, butter, cinnamon, apples, honey, yogurt
STEP = [80, 97, 114, 131, 148, 165]                                          # cut, dice, butter and cinnamon, cook, bake, spoon over
W = 0.68
def at(x, y): return ((x / 1080 - 0.5) * W, (960 - y) / 1080 * W)

stone = mat('counter', (0.030, 0.062, 0.066), 0.42, **{'Specular IOR Level': 0.12}); n, l = stone.node_tree.nodes, stone.node_tree.links
t1 = texture(stone, 'ShaderNodeTexNoise', 7); t1.inputs['Detail'].default_value = 8; t1.inputs['Distortion'].default_value = 0.8; ramp_by(stone, t1.outputs[0], [(0.25, (0.016, 0.037, 0.040)), (0.55, (0.019, 0.043, 0.046)), (0.80, (0.024, 0.050, 0.053))]); smudged(stone, 0.46, 0.56, 9); bumpy(stone, 'ShaderNodeTexNoise', 300, 0.12, 0.0005)
box('counter', (2, 2.6, 0.03), (0, 0, -0.015), stone, 0)


def rrect(name, w, h, r, levels, m, parent=None, N=14):
    ring = [(sx * (w / 2 - r), sy * (h / 2 - r), math.cos(math.radians(a0 + 90 * i / (N - 1))), math.sin(math.radians(a0 + 90 * i / (N - 1)))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(N)]; K = len(ring); pts, fs = [], []
    for k, (o_, z) in enumerate(levels):
        pts += [(cx + max(0.001, r + o_) * c + (min(0, r + o_ - 0.001)) * (1 if cx > 0 else -1), cy + max(0.001, r + o_) * s + (min(0, r + o_ - 0.001)) * (1 if cy > 0 else -1), z) for cx, cy, c, s in ring]
        if k: fs += [((k - 1) * K + i, (k - 1) * K + (i + 1) % K, k * K + (i + 1) % K, k * K + i) for i in range(K)]
    fs.append(tuple((len(levels) - 1) * K + i for i in range(K))); return mesh(name, pts, fs, m, parent, 50)


# ---- the sheet pan, with paper ----
TX, TY = at(262, 1150); steel = smudged(mat('tray', (0.62, 0.61, 0.59), 0.32, Metallic=0.9), 0.26, 0.48, 30)
tray = rrect('tray', 0.270, 0.452, 0.022, [(0, 0.016), (0.0035, 0.0185), (0.0015, 0.0205), (-0.003, 0.019), (-0.010, 0.0035), (-0.013, 0.002)], steel); tray.location = (TX, TY, 0)
paper = mat('baking paper', (0.47, 0.34, 0.21), 0.75, **{'Subsurface Weight': 0.1, 'Subsurface Scale': 0.002}); gx, gy = np.meshgrid(np.linspace(-0.117, 0.117, 90), np.linspace(-0.207, 0.207, 150)); ed = np.minimum(0.117 - np.abs(gx), 0.207 - np.abs(gy))
gz = 0.0030 + 0.0005 * np.abs(waves2(gx, gy, 0.11, 9)) + 0.0002 * np.abs(waves2(gx, gy, 0.03, 10)) + 0.005 * np.exp(-ed / 0.006); ix = np.arange(gx.size).reshape(gx.shape); qd = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
npmesh('paper', np.stack([gx, gy, gz], -1).reshape(-1, 3), qd, paper).location = (TX, TY, 0)

# ---- tortillas: whole, cut, buttered and dusted, baked. One set of fields, so nothing jumps ----
tort = mat('tortilla', (0.8, 0.7, 0.5), 0.55, **{'Subsurface Weight': 0.12, 'Subsurface Scale': 0.002, 'Coat Roughness': 0.22}); n, l = tort.node_tree.nodes, tort.node_tree.links; B = n['Principled BSDF']; br = attr(tort, 'brown')
r1 = ramp_by(tort, br, [(0.0, (0.84, 0.73, 0.52)), (0.34, (0.80, 0.64, 0.40)), (0.58, (0.62, 0.35, 0.14)), (1.0, (0.28, 0.11, 0.035))], None); r2 = ramp_by(tort, br, [(0.0, (0.66, 0.36, 0.100)), (0.28, (0.54, 0.245, 0.058)), (0.52, (0.33, 0.115, 0.024)), (0.85, (0.120, 0.038, 0.010))], None)
mx = n.new('ShaderNodeMixRGB'); l.new(attr(tort, 'bake'), mx.inputs[0]); l.new(r1.outputs[0], mx.inputs[1]); l.new(r2.outputs[0], mx.inputs[2]); prev = mx.outputs[0]; ca = attr(tort, 'cin')
for sc, lo, hi, amt, c in ((70, 0.25, 0.60, 0.60, (0.62, 0.33, 0.095)), (420, 0.52, 0.61, 0.85, (0.27, 0.080, 0.018)), (1100, 0.54, 0.62, 0.85, (0.18, 0.050, 0.011))):
    tx, mr, mm, m2 = texture(tort, 'ShaderNodeTexNoise', sc), n.new('ShaderNodeMapRange'), n.new('ShaderNodeMath'), n.new('ShaderNodeMixRGB'); tx.inputs['Detail'].default_value = 4; mm.operation = 'MULTIPLY'
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value, mr.inputs['To Max'].default_value = lo, hi, amt; l.new(tx.outputs[0], mr.inputs['Value']); l.new(mr.outputs[0], mm.inputs[0]); l.new(ca, mm.inputs[1]); l.new(mm.outputs[0], m2.inputs[0]); l.new(prev, m2.inputs[1]); m2.inputs[2].default_value = (*c, 1); prev = m2.outputs[0]
fin = n.new('ShaderNodeMixRGB'); fin.blend_type = 'MULTIPLY'; l.new(attr(tort, 'bake'), fin.inputs[0]); l.new(prev, fin.inputs[1]); fin.inputs[2].default_value = (0.86, 0.80, 0.66, 1); l.new(fin.outputs[0], B.inputs['Base Color']); cw = n.new('ShaderNodeMath'); cw.operation = 'MULTIPLY'; cw.inputs[1].default_value = 0.55; l.new(ca, cw.inputs[0]); dry = n.new('ShaderNodeMapRange'); dry.inputs['To Min'].default_value, dry.inputs['To Max'].default_value = 1.0, 0.18; l.new(attr(tort, 'bake'), dry.inputs['Value']); cw2 = n.new('ShaderNodeMath'); cw2.operation = 'MULTIPLY'; l.new(cw.outputs[0], cw2.inputs[0]); l.new(dry.outputs[0], cw2.inputs[1]); l.new(cw2.outputs[0], B.inputs['Coat Weight'])
RT = 0.0955
def rim(a, k): return RT * (1 + 0.010 * np.sin(2 * a + k) + 0.007 * np.sin(5 * a + 2 * k))
def fields(x, y, k): k = k * 3; return np.clip(waves2(x, y, 0.030, 40 + k) - 0.75, 0, 1.6), np.clip(waves2(x, y, 0.012, 50 + k) - 0.9, 0, 1.5)
def brown(x, y, k, e):
    k = k * 3
    bl, sm = fields(x, y, k // 3); return 0.10 + 0.40 * bl + 0.30 * sm + 0.08 * waves2(x, y, 0.05, 60 + k) + 0.05 * waves2(x, y, 0.005, 70 + k)


class Wedge:
    n = 56
    def __init__(s, k, j):
        N = s.n; u, v = np.meshgrid(np.linspace(0, 1, N), np.linspace(-1, 1, N)); u = 1 - (1 - u) ** 1.25; v = np.sign(v) * (1 - (1 - np.abs(v)) ** 1.25); mid = j * math.tau / 8 + 0.2 + 0.3 * k; half = math.tau / 16; a = mid + half * v
        rad = 0.0005 + (rim(a, k) - 0.0005) * u; x, y = rad * np.cos(a), rad * np.sin(a); e = np.minimum((1 - np.abs(v)) * half * rad, (1 - u) * RT); th = np.sqrt(np.clip(1 - (1 - np.clip(e / 0.0011, 0, 1)) ** 2, 0, 1)); bl, sm = fields(x, y, k)
        r = np.random.RandomState(k * 10 + j); s.mid, s.x, s.y, s.e, s.r = mid, x, y, e, r; s.c = (0.062 * math.cos(mid), 0.062 * math.sin(mid)); lx, ly = x - s.c[0], y - s.c[1]
        s.raw = (0.0007 * waves2(x, y, 0.07, 80 + k) + 0.0011 + 0.0009 * th + 0.0008 * bl); q, c1, c2 = r.uniform(0, math.pi), r.uniform(5, 11), r.uniform(-2, 5); p, w = lx * math.cos(q) + ly * math.sin(q), -lx * math.sin(q) + ly * math.cos(q)
        s.done = 0.0016 + 0.0009 * th + 0.0030 * bl * np.clip(e / 0.006, 0, 1) + 0.0010 * sm * np.clip(e / 0.006, 0, 1) + np.clip(c1 * p * p + c2 * w * w, 0, 0.02) + 0.0008 * waves2(x, y, 0.045, 90 + 8 * k + j)
        s.b0 = brown(x, y, k, e); s.b1 = np.clip(s.b0 + 0.10 + 0.55 * np.exp(-e / 0.0045) + 0.10 * waves2(x, y, 0.035, 95 + 8 * k + j), 0, 1); ix = np.arange(N * N).reshape(N, N); qd = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); s.y0 = y
        z = np.zeros(N * N * 2); s.o = npmesh('wedge', np.zeros((N * N * 2, 3)), np.concatenate([qd, qd[:, ::-1] + N * N]), tort, dict(brown=z, bake=z, cin=z)); s.turn = r.uniform(-0.16, 0.16)
    def set(s, org, gap, cin_, bake):
        g = 0.0085 * gap; k = 1 - 0.05 * bake; cx, cy = s.c; x, y = (s.x - cx) * k, (s.y - cy) * k; t = s.turn * gap; X, Y = x * math.cos(t) - y * math.sin(t) + cx + g * math.cos(s.mid), x * math.sin(t) + y * math.cos(t) + cy + g * math.sin(s.mid); Z = s.raw * (1 - bake) + s.done * bake
        bot = Z - 0.0018 * np.clip(s.e / 0.0012, 0, 1) ** 0.5; me = s.o.data; me.vertices.foreach_set('co', np.concatenate([np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([X, Y, bot], -1).reshape(-1, 3)]).astype('f4').ravel())
        edge = np.clip((cin_ * 1.35 - (RT - s.y0) / (2 * RT)) / 0.22, 0, 1) if 0 < cin_ < 1 else np.full(s.x.shape, float(cin_))       # the dusting sweeps down the tray
        for nm, v in (('brown', s.b0 * (1 - bake) + s.b1 * bake), ('bake', np.full(s.x.shape, float(bake))), ('cin', edge)): me.attributes[nm].data.foreach_set('value', np.tile(v.ravel(), 2).astype('f4'))
        me.update(); s.o.location = org


def whole(k):
    N = 180; u, a = np.meshgrid(np.linspace(0, 1, 90), np.linspace(0, math.tau, N)); r = rim(a, k) * (1 - (1 - u) ** 1.3); x, y = r * np.cos(a), r * np.sin(a); e = rim(a, k) - r; bl, sm = fields(x, y, k)
    z = 0.0007 * waves2(x, y, 0.07, 80 + k) + 0.0011 + 0.0009 * np.sqrt(np.clip(1 - (1 - np.clip(e / 0.0011, 0, 1)) ** 2, 0, 1)) + 0.0008 * bl; ix = np.arange(u.size).reshape(u.shape); qd = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); o = u.size
    return npmesh('tortilla', np.concatenate([np.stack([x, y, z], -1).reshape(-1, 3), np.stack([x, y, z - 0.0018 * np.clip(e / 0.0012, 0, 1) ** 0.5], -1).reshape(-1, 3)]), np.concatenate([qd, qd[:, ::-1] + o]), tort, dict(brown=np.tile(brown(x, y, k, e).ravel(), 2), bake=np.zeros(o * 2), cin=np.zeros(o * 2)))
ORG = [Vector((TX, TY + 0.1015, 0.0066)), Vector((TX, TY - 0.1015, 0.0066))]; WH = [whole(k) for k in (0, 1)]; WD = [[Wedge(k, j) for j in range(8)] for k in (0, 1)]

# ---- the pan ----
PX, PY = at(788, 1010); enamel = smudged(mat('enamel', (0.80, 0.74, 0.62), 0.16, **{'Coat Weight': 0.4, 'Coat Roughness': 0.05}), 0.12, 0.26, 25); navy = mat('navy enamel', (0.012, 0.030, 0.060), 0.18, **{'Coat Weight': 0.5})
pan = group((PX, PY, 0)); lathe('pan', [(0, 0.005), (0.096, 0.005), (0.103, 0.008), (0.113, 0.032), (0.1155, 0.041)], enamel, pan, 192); lathe('pan rim', [(0.1155, 0.041), (0.1170, 0.0425), (0.1185, 0.041), (0.1160, 0.031), (0.1060, 0.004), (0.098, 0.0)], navy, pan, 192)
hd = rrect('handle', 0.15, 0.027, 0.013, [(-0.002, 0.026), (0, 0.029), (0, 0.035), (-0.004, 0.039)], navy, pan); hd.location = (0.185 * math.cos(0.62), 0.185 * math.sin(0.62), 0); hd.rotation_euler = (0, 0, 0.62)

# ---- apples ----
ask = mat('apple', (0.5, 0.03, 0.02), 0.42, **{'Coat Weight': 0.18, 'Coat Roughness': 0.30, 'Subsurface Weight': 0.08, 'Subsurface Scale': 0.004}); ramp_by(ask, attr(ask, 'streak'), [(0.0, (0.30, 0.006, 0.008)), (0.45, (0.50, 0.020, 0.014)), (0.72, (0.66, 0.15, 0.035)), (1.0, (0.78, 0.50, 0.13))]); wood_s = mat('stem', (0.10, 0.055, 0.022), 0.8)
def apple(k, x, y):
    r = np.random.RandomState(k); N, M_ = 200, 90; a, p = np.meshgrid(np.linspace(0, math.tau, N), np.linspace(0.0, math.pi, M_)); R = 0.0395
    rad = R * np.sin(p) * (1.02 + 0.03 * np.sin(5 * a + k) * np.cos(p / 2) ** 2 + 0.02 * np.sin(2 * a + k)); z = R * (0.93 * np.cos(p) - 0.60 * np.exp(-(p / 0.34) ** 2) + 0.30 * np.exp(-((math.pi - p) / 0.3) ** 2)) + R * 0.80
    st = 0.34 + 0.11 * sum(np.sin(f * a + r.uniform(0, 6.28)) * r.uniform(0.3, 1) for f in (3, 7, 13, 23, 41, 67)) / 2 + 0.55 * np.exp(-(p / 0.50) ** 2) + 0.10 * waves2(rad * np.cos(a) * 1.0, rad * np.sin(a), 0.012, k); ix = np.arange(a.size).reshape(a.shape); qd = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
    g = group((PX + x, PY + y, 0.006), (r.uniform(-0.2, 0.2), r.uniform(-0.2, 0.2), r.uniform(0, 6))); npmesh('apple', np.stack([rad * np.cos(a), rad * np.sin(a), z], -1).reshape(-1, 3), qd[:, ::-1], ask, dict(streak=np.clip(st, 0, 1)), g)
    c = bpy.data.curves.new('stem', 'CURVE'); c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', 0.0014, 4; s = c.splines.new('NURBS'); s.points.add(3); s.order_u, s.use_endpoint_u = 4, True
    for q, co in zip(s.points, ((0, 0, 0.040), (0.0005, 0, 0.052), (0.004, 0.001, 0.064), (0.011, 0.003, 0.072))): q.co = (*co, 1)
    o = bpy.data.objects.new('stem', c); scene.collection.objects.link(o); o.parent = g; c.materials.append(wood_s); return g
AP = [apple(3, -0.042, 0.022), apple(8, 0.040, 0.034), apple(5, 0.006, -0.046)]
def pan_st(): return [lathe('pp', [(0, 0.0051), (0.096, 0.0051), (0.103, 0.008), (0.113, 0.032), (0.117, 0.2)], enamel, None, 64)]
DI = heap('pan_apple2', 92, 0.0178, lambda k: (0.075 * math.sqrt((k * 0.618) % 1) * math.cos(k * 2.4), 0.075 * math.sqrt((k * 0.618) % 1) * math.sin(k * 2.4), 0.03 + 0.008 * k), pan_st); DM = [o.matrix_world.copy() for o in DI]
for o, m_ in zip(DI, DM): m_.translation += Vector((PX, PY, 0))
SRC = [Vector((PX + x, PY + y, 0.03)) for x, y in ((-0.042, 0.022), (0.040, 0.034), (0.006, -0.046))]
rr = np.random.RandomState(6); pq = rr.uniform(0, 6.28, 6); pool = lathe('pan syrup', [(0, 0.0072), (0.080, 0.0071), (0.092, 0.0068), (0.0965, 0.0052)], syrup, None, 200, shape=lambda p, a: Vector((p.x, p.y, 0)) * (1 + 0.5 * sum(0.03 * math.sin((i + 2) * a + pq[i]) for i in range(6)) - 0.03) + Vector((0, 0, p.z))); pool.location = (PX, PY, 0)

# ---- butter, cinnamon, honey, yogurt ----
def lid(k): return group((0, 0, 0))
bx, by = at(930, 1292); BUT = group((bx, by, 0), (0, 0, -0.22)); wrap = mat('wrapper', (0.72, 0.70, 0.66), 0.5); butter = mat('butter', (0.90, 0.72, 0.30), 0.38, **{'Subsurface Weight': 0.4, 'Subsurface Scale': 0.006}); bumpy(butter, 'ShaderNodeTexNoise', 60, 0.25, 0.001)
ux, uy = np.meshgrid(np.linspace(-0.058, 0.058, 60), np.linspace(-0.034, 0.034, 40)); uz = 0.0008 + 0.0011 * np.abs(waves2(ux, uy, 0.03, 21)) + 0.0006 * np.abs(waves2(ux, uy, 0.009, 22)) + 0.010 * np.clip((np.abs(uy) - 0.022) / 0.012, 0, 1) ** 1.5; iy = np.arange(ux.size).reshape(ux.shape); npmesh('wrap', np.stack([ux, uy, uz], -1).reshape(-1, 3), np.stack([iy[:-1, :-1], iy[:-1, 1:], iy[1:, 1:], iy[1:, :-1]], -1).reshape(-1, 4), wrap, None, BUT)
for xx, ww, rz in ((-0.010, 0.068, 0), (0.0335, 0.009, 0.10), (0.0465, 0.009, -0.16)): b = box('butter', (ww, 0.034, 0.030), (0, 0, 0), butter, 0.0016); b.parent = BUT; b.location = (xx, 0, 0.017); b.rotation_euler = (0, 0, rz)
small = [(0, 0.003), (0.020, 0.003), (0.024, 0), (0.027, 0.002), (0.0355, 0.014), (0.0370, 0.020), (0.0362, 0.0212), (0.0345, 0.0195), (0.026, 0.006), (0, 0.005)]
cx_, cy_ = at(905, 1455); CIN = group((cx_, cy_, 0)); lathe('cin bowl', small, ceramic, CIN, 128); pw = bumpy(mottled(mat('powder', (0.30, 0.10, 0.025), 0.95), (0.24, 0.075, 0.018), (0.38, 0.135, 0.035), 120), 'ShaderNodeTexNoise', 500, 0.6, 0.001); lathe('powder', [(0, 0.0235), (0.010, 0.0215), (0.022, 0.0165), (0.0325, 0.0150)], pw, CIN, 128, shape=lambda p, a: p * (1 + 0.03 * math.sin(3 * a)))
bark = bumpy(mottled(mat('bark', (0.28, 0.11, 0.04), 0.7), (0.20, 0.070, 0.024), (0.36, 0.16, 0.065), 70), 'ShaderNodeTexNoise', 260, 0.5, 0.001)
for q, (dx, dy, rz) in enumerate(((0.050, 0.008, 1.25), (0.066, 0.004, 1.42))):
    th = np.linspace(0, 1, 70); pr = [((0.0062 - 0.0030 * abs(2 * t - 1)) * math.sin((2 * t - 1) * 4.4), 0.0070 + (0.0062 - 0.0030 * abs(2 * t - 1)) * math.cos((2 * t - 1) * 4.4)) for t in th]; pts = [(X, yy, zz) for X in np.linspace(-0.042, 0.042, 12) for yy, zz in pr]; c = mesh('quill', pts, [(i * 70 + j, i * 70 + j + 1, (i + 1) * 70 + j + 1, (i + 1) * 70 + j) for i in range(11) for j in range(69)], bark, CIN); so = c.modifiers.new('t', 'SOLIDIFY'); so.thickness = 0.0009; c.location = (dx, dy, 0); c.rotation_euler = (0, 0, rz)
hx_, hy_ = at(590, 1292); HON = group((hx_, hy_, 0)); lathe('honey bowl', small, ceramic, HON, 128); hm = mat('honey', (0.80, 0.33, 0.025), 0.04, **{'Transmission Weight': 0.6, 'IOR': 1.48, 'Coat Weight': 0.5, 'Coat Roughness': 0.03, 'Subsurface Weight': 0.15, 'Emission Color': (0.9, 0.35, 0.03, 1), 'Emission Strength': 0.05}); lathe('honey', [(0, 0.0165), (0.026, 0.0163), (0.0325, 0.0168), (0.0340, 0.0178)], hm, HON, 128)
beech = bumpy(mat('beech', (0.55, 0.33, 0.15), 0.55), 'ShaderNodeTexNoise', 200, 0.2, 0.0005); prof = [(0, -0.020)] + [(0.0095 * math.sin(math.pi * (0.16 + 0.70 * i / 6)) + (0.0 if j in (0, 3) else 0.0022), -0.020 + 0.0045 * i + 0.0011 * j) for i in range(7) for j in range(4)] + [(0.0036, 0.014), (0.0030, 0.02), (0.0030, 0.075), (0.0042, 0.082), (0, 0.084)]
dp = lathe('dipper', prof, beech, HON, 64); dp.location = (0.004, 0.004, 0.0225); dp.rotation_euler = (math.radians(80), 0, math.radians(128))
gloss = lathe('dipper honey', [(max(0, r + 0.0012), z) for r, z in prof[:20]], hm, HON, 64); gloss.location, gloss.rotation_euler = dp.location, dp.rotation_euler
yx, yy_ = at(745, 1412); SC = 1.42; YOG = group((yx, yy_, 0)); YOG.scale = (SC,) * 3; lathe('dip bowl', DIP, ceramic, YOG, 160); yo, topping, one = apple_dip(False); DUST = [o for o in topping if o.name.startswith('speck')]; TOPS = [o for o in topping if o not in DUST]
for o in [yo, one] + topping: mw = o.matrix_world.copy(); o.parent = YOG; o.matrix_basis = mw
TB = [(o, o.matrix_basis.copy()) for o in TOPS]

# ---- light: one big warm kitchen light, high on the left, and a little sky from the right ----
area((-0.55, 0.55, 1.05), (0.02, -0.15, 0), 24, 0.42, (1.0, 0.90, 0.76)); area((0.9, -0.5, 1.2), (0, -0.1, 0), 5.5, 1.1, (0.78, 0.88, 1.0)); world((0.75, 0.82, 0.90), 0.22); scene.view_settings.exposure = 0.55
DC = 1.75  ; cam = camera(24 * DC / (W * 16 / 9)); cam.data.sensor_height = 24; cam.location = (0, 0, DC); cam.rotation_euler = (0, 0, 0)
GROUPS = [None, BUT, CIN, None, HON, YOG]; BASE = [None if g is None else g.location.copy() for g in GROUPS]


def fall(k, i):
    """Height above the counter and whether it is in the picture yet: five frames of falling, a small bounce."""
    d = k - LAND[i]
    if d < -5: return None
    if d < 0: return 0.34 * (1 - ((d + 5) / 5) ** 2)
    return 0.010 * abs(math.sin(d * 1.1)) * math.exp(-d / 1.6) if 0 < d < 7 else 0.0


def pose(f):
    k = f - 1000; t = lambda i, d: smooth((k - STEP[i] + 1) / d) if k >= STEP[i] else 0.0
    for i, g in enumerate(GROUPS):
        if g is None: continue
        h = fall(k, i); g.location = BASE[i] + Vector((0, 0, h or 0))
        for o in g.children_recursive: o.hide_render = h is None
    # tortillas
    h = fall(k, 0); cut, dust, bake = t(0, 6), t(2, 11), t(4, 13)
    for q in (0, 1):
        WH[q].hide_render = h is None or cut > 0; WH[q].location = ORG[q] + Vector((0, 0, (h or 0) * (1 + 0.25 * q)))
        for w in WD[q]: w.o.hide_render = cut <= 0; (w.set(ORG[q], cut, dust if dust < 1 else 1.0, bake) if cut > 0 else None)
    # apples: whole, diced, cooked, over the yogurt
    h = fall(k, 3); dc, ck, sp = t(1, 7), t(3, 13), t(5, 9)
    for q, g in enumerate(AP):
        g.location = SRC[q] * 1.0; g.location.z = 0.006 + (h or 0)
        for o in g.children: o.hide_render = h is None or dc > 0
    cook(ck)
    for q, (o, m_) in enumerate(zip(DI, DM)):
        left = q % 9 == 0; o.hide_render = dc <= 0 or (sp > 0.25 and not left); s = (0.35 + 0.65 * dc) * (1 - 0.10 * ck); p = SRC[q % 3].lerp(m_.translation, dc); p.z += 0.03 * math.sin(math.pi * dc) * (q % 4) / 3; o.matrix_world = Matrix.LocRotScale(p, m_.to_quaternion(), Vector((s,) * 3))
    pool.hide_render = ck <= 0.02; s = (0.25 + 0.75 * ck) * (1 - 0.45 * sp); pool.scale = (s * (1 - 0.25 * sp), s, 1)
    for o, b in TB: o.hide_render = sp <= 0.2 or (o.location.z < 0.03 and 'die' in o.name); o.matrix_basis = Matrix.Translation((0, 0, 0.05 * (1 - sp))) @ b
    for o in DUST: o.hide_render = sp < 1
    one.hide_render = True
    bpy.context.view_layer.update()


if __name__ == '__main__': run(pose)
