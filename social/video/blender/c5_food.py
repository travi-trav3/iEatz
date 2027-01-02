# The dinner for C5, made for the film (F-036): a bowl of turkey and bean chili. Modelled and photographed here, then printed on the card.
#   python c5_food.py <out folder> --frames 0 --w 1000 --samples 200
# Everything in it is small, wet and irregular, which is what code can do well: beans, browned crumbles, corn, scallion, yogurt.
from c3_crisps import *

scene.render.resolution_y = round(args.w * 0.9)
R0 = 0.0785                                                                  # radius of the chili's surface
rg = np.random.RandomState(12)
S, n = 0.172, 1100; a = np.linspace(-S / 2, S / 2, n); X, Y = np.meshgrid(a, a); RR = np.hypot(X, Y)


def fields(waves, seed):
    r = np.random.RandomState(seed); f = np.fft.fftfreq(n, S / n); k = np.hypot(*np.meshgrid(f, f)); out = np.zeros((n, n))
    for wl, h in waves:
        g = np.fft.ifft2(np.fft.fft2(r.randn(n, n)) * np.exp(-((k * wl - 1) / 0.45) ** 2)).real; out += h * g / g.std()
    return out


# ---- what is in it, and where ----
YOG = (0.020, 0.022, 0.0250)                                                 # the spoon of yogurt: x, y, radius
pieces = []                                                                  # kind, x, y, half size
def scatter(kind, count, r, gap, edge=0.96):
    t = 0
    while count and t < 20000:
        t += 1; q, b = (R0 * edge - r) * math.sqrt(rg.rand()), rg.uniform(0, math.tau); x, y = q * math.cos(b), q * math.sin(b)
        if math.hypot(x - YOG[0], y - YOG[1]) < YOG[2] * 0.93 + r * 0.4: continue
        if any(math.hypot(x - p[1], y - p[2]) < (r + p[3]) * gap for p in pieces): continue
        pieces.append((kind, x, y, r)); count -= 1
scatter('bean', 40, 0.0074, 0.92); scatter('meat', 62, 0.0066, 0.80); scatter('corn', 34, 0.0042, 0.84); scatter('meat', 210, 0.0044, 0.72); scatter('meat', 320, 0.0025, 0.66)

# ---- the sauce: thick, and it climbs whatever is sitting in it ----
LEVEL = 0.052
z = LEVEL + 0.0007 * fields([(0.022, 1), (0.011, 0.6)], 3) + 0.00019 * fields([(0.0045, 1), (0.0024, 0.55), (0.0013, 0.22)], 4) + 0.0016 * np.clip((RR - R0 + 0.006) / 0.006, 0, 1) ** 2 + 0.004 * (1 - (RR / R0) ** 2)
for kind, x, y, r in pieces:
    d = np.hypot(X - x, Y - y); z += (0.18 * r) * np.exp(-np.clip(d - r * 0.9, 0, 1) / 0.0016) * (d > r * 0.3)
H = lambda x, y: float(z[int(np.clip((y + S / 2) / S * (n - 1), 0, n - 1)), int(np.clip((x + S / 2) / S * (n - 1), 0, n - 1))])
sauce = mat('sauce', (0.3, 0.04, 0.01), 0.2, **{'Subsurface Weight': 0.12, 'Subsurface Scale': 0.003, 'Coat Weight': 0.16, 'Coat Roughness': 0.16}); smudged(sauce, 0.24, 0.55, 90)
tone = np.clip(0.45 + 0.16 * fields([(0.012, 1), (0.005, 0.7)], 9) + 0.10 * fields([(0.0016, 1)], 10), 0, 1)
ramp_by(sauce, attr(sauce, 'tone'), [(0.0, (0.085, 0.010, 0.003)), (0.45, (0.235, 0.032, 0.006)), (0.75, (0.36, 0.060, 0.010)), (1.0, (0.48, 0.125, 0.020))])
idx = np.arange(n * n).reshape(n, n); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); q = q[(RR < R0 + 0.0012).ravel()[q].all(1)]
npmesh('sauce', np.stack([X, Y, z], -1).reshape(-1, 3), q, sauce, dict(tone=tone))

# ---- materials of the pieces: everything has been in the pot, so the low side of everything is stained ----
def stained(m, stops, src, coat=0.45, rough=(0.22, 0.5)):
    """Colour by attribute, then sauce creeping up from where the piece sits (attribute 'wet')."""
    nn, l = m.node_tree.nodes, m.node_tree.links; r = ramp_by(m, src, stops, None); mx = nn.new('ShaderNodeMixRGB'); mx.inputs[2].default_value = (0.25, 0.034, 0.006, 1)
    l.new(attr(m, 'wet'), mx.inputs[0]); l.new(r.outputs[0], mx.inputs[1]); l.new(mx.outputs[0], nn['Principled BSDF'].inputs['Base Color']); smudged(m, *rough, 160); return m
meat = mat('browned turkey', (0.4, 0.2, 0.1), 0.45, **{'Subsurface Weight': 0.12, 'Subsurface Scale': 0.002, 'Coat Weight': 0.20, 'Coat Roughness': 0.22})
stained(meat, [(0.0, (0.060, 0.022, 0.007)), (0.35, (0.185, 0.072, 0.022)), (0.65, (0.325, 0.150, 0.052)), (1.0, (0.47, 0.255, 0.105))], attr(meat, 'tone'), rough=(0.3, 0.62)); bumpy(meat, 'ShaderNodeTexNoise', 1500, 0.5, 0.0004)
beanm = mat('kidney bean', (0.18, 0.02, 0.012), 0.2, **{'Subsurface Weight': 0.10, 'Subsurface Scale': 0.002, 'Coat Weight': 0.25, 'Coat Roughness': 0.12})
stained(beanm, [(0.0, (0.060, 0.006, 0.005)), (0.5, (0.145, 0.016, 0.011)), (0.85, (0.235, 0.042, 0.024)), (1.0, (0.34, 0.10, 0.055))], attr(beanm, 'tone'), rough=(0.24, 0.44))
cornm = mat('corn', (0.85, 0.5, 0.05), 0.22, **{'Subsurface Weight': 0.35, 'Subsurface Scale': 0.003, 'Coat Weight': 0.4, 'Coat Roughness': 0.08})
stained(cornm, [(0.0, (0.72, 0.30, 0.012)), (0.5, (0.83, 0.45, 0.030)), (1.0, (0.90, 0.62, 0.12))], attr(cornm, 'tone'), rough=(0.16, 0.34))


def ball(nu, nv):
    u, v = np.meshgrid(np.linspace(0, math.tau, nu, endpoint=False), np.linspace(0, math.pi, nv)); P = np.stack([np.sin(v) * np.cos(u), np.sin(v) * np.sin(u), np.cos(v)], -1).reshape(-1, 3)
    i = np.arange(nu * nv).reshape(nv, nu); return P, np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)
def w3(P, wl, seed, m=22):
    r = np.random.RandomState(seed); o = np.zeros(len(P))
    for _ in range(m): k = r.randn(3); k *= math.tau / wl * r.uniform(0.6, 1.4) / np.linalg.norm(k); o += np.cos(P @ k + r.uniform(0, math.tau))
    return o / math.sqrt(m / 2)
def turn(seed, tilt=math.pi):
    r = random.Random(seed); return np.array(((Quaternion((0, 0, 1), r.uniform(0, math.tau)) @ Quaternion(Vector((r.uniform(-1, 1), r.uniform(-1, 1), 0)).normalized(), r.uniform(-tilt, tilt))).to_matrix()))


BP, BF = ball(72, 48); CP, CF = ball(40, 28)
for k, (kind, x, y, r) in enumerate(pieces):
    sd = 1000 + k * 7; rr_ = np.random.RandomState(sd)
    if kind == 'meat':
        P = BP * np.array([1, rr_.uniform(0.7, 0.95), rr_.uniform(0.62, 0.85)]); Q = P * r
        g1, g2, g3 = w3(Q, r * 1.5, sd), w3(Q, max(0.0026, r * 0.55), sd + 1), w3(Q, 0.0013, sd + 2)          # torn lumps, then strands, then grain
        cr = np.abs(g2); Q = P * (r * (1 + 0.20 * g1 - 0.15 * np.exp(-(cr / 0.28) ** 2)) + 0.00017 * g3)[:, None]
        tn = 0.50 + 0.17 * w3(Q, 0.007, sd + 3) + 0.13 * g3 - 0.30 * np.exp(-(cr / 0.22) ** 2) + rr_.uniform(-0.12, 0.14); M, F_, sink, m = turn(sd), BF, 0.10, meat
    elif kind == 'bean':
        L_, W_, T_ = r * rr_.uniform(1.0, 1.14), r * rr_.uniform(0.56, 0.63), r * rr_.uniform(0.50, 0.57); t = BP[:, 0]
        Q = np.stack([t * L_, BP[:, 1] * W_ * (1 + 0.10 * t), BP[:, 2] * T_], 1); Q[:, 1] += 0.30 * W_ * (1 - t * t) * 1.15 - 0.55 * W_ * np.exp(-(t / 0.30) ** 2) * np.clip(-BP[:, 1], 0, 1) ** 2 * -1 - 0.3 * W_   # bent, with the hilum's dimple on the inside
        Q += BP * (0.00010 * w3(Q, 0.006, sd) + 0.00005 * w3(Q, 0.0018, sd + 1))[:, None]
        tn = 0.42 + 0.16 * w3(Q, 0.010, sd + 2) + 0.05 * w3(Q, 0.0012, sd + 4) + rr_.uniform(-0.15, 0.15) + 0.55 * np.exp(-((BP[:, 0] / 0.20) ** 2 + ((BP[:, 1] + 0.95) / 0.18) ** 2)); M, F_, sink, m = turn(sd, 0.75), BF, 0.06, beanm
    else:
        t = CP[:, 2]; Q = np.sign(CP) * np.abs(CP) ** 0.72 * np.array([0.95, 0.62, 1.15]) * r; taper = 0.72 + 0.28 * np.clip((t + 1) / 1.3, 0, 1); Q[:, :2] *= taper[:, None]; dent = np.exp(-((CP[:, 0] / 0.5) ** 2 + (CP[:, 1] / 0.5) ** 2)) * (t > 0); Q[:, 2] -= dent * r * 0.22
        Q += CP * (0.00016 * w3(Q, 0.004, sd))[:, None]; tn = 0.55 + 0.13 * w3(Q, 0.005, sd + 1) - 0.4 * (t < -0.8) + rr_.uniform(-0.1, 0.1); M, F_, sink, m = turn(sd), CF, 0.12, cornm
    Q = Q @ M.T; hz = LEVEL + 0.004 * (1 - (x * x + y * y) / R0 ** 2); top_ = Q[:, 2].max(); z0 = hz + top_ * (0.18 if kind != 'corn' else 0.30) - sink * r; wl_ = hz + 0.18 * r - z0
    wet = np.clip(1 - (Q[:, 2] - wl_) / (0.45 * r) + 0.35 * w3(Q, 0.004, sd + 5), 0, 1) * 0.85 + np.clip(0.55 * w3(Q, 0.005, sd + 6) - 0.25, 0, 0.55)
    npmesh(kind, Q + np.array([x, y, z0]), F_, m, dict(tone=np.clip(tn, 0, 1), wet=np.clip(wet, 0, 0.9)))
bpy.context.view_layer.update()

# ---- a spoon of thick yogurt, folded over itself as it left the spoon ----
yog = mat('yogurt', (0.90, 0.885, 0.84), 0.30, **{'Subsurface Weight': 0.5, 'Subsurface Scale': 0.006, 'Coat Weight': 0.25, 'Coat Roughness': 0.15})
m1, m2 = 260, 130; th, s = np.meshgrid(np.linspace(0, math.tau, m1, endpoint=False), np.linspace(0, 1, m2)); ph = th + 2.3 * (1 - s) ** 1.2
edge = YOG[2] * (1 + 0.10 * np.sin(2 * th + 0.8) + 0.055 * np.sin(3 * th + 2) + 0.03 * np.sin(5 * th + 1)); x_, y_ = s * edge * np.cos(th), s * edge * np.sin(th) * 0.92
dome = 0.0125 * np.sqrt(np.clip(1 - s ** 2.6, 0, 1)); folds = 0.0019 * np.sin(2 * ph + 7.5 * s) * np.sin(math.pi * np.clip(s * 1.05, 0, 1)) ** 0.8 + 0.0010 * np.sin(3 * ph - 11 * s + 1) * np.sin(math.pi * s); peak = 0.0042 * np.exp(-(np.hypot(x_ + 0.004, y_ - 0.003) / 0.0052) ** 2)
zy = dome + folds + peak + 0.00016 * waves2(x_, y_, 0.004, 5); gx, gy = x_ + YOG[0] + 0.0035 * np.exp(-(s / 0.2) ** 2), y_ + YOG[1]
base = np.vectorize(H)(gx, gy); i = np.arange(m1 * m2).reshape(m2, m1); YF = np.stack([i[:-1], i[1:], np.roll(i, -1, 1)[1:], np.roll(i, -1, 1)[:-1]], -1).reshape(-1, 4)
npmesh('yogurt', np.stack([gx, gy, base * 0.5 + (LEVEL + 0.004) * 0.5 + zy - 0.0008 - 0.002 * (s > 0.985)], -1).reshape(-1, 3), YF, yog)

# ---- scallion rings, a little chilli, pepper: they fall on whatever is on top ----
from mathutils.bvhtree import BVHTree
V, Fc = [], []
for o in scene.objects:
    if o.type == 'MESH': k0 = len(V); V += [v.co[:] for v in o.data.vertices]; Fc += [tuple(k0 + j for j in p.vertices) for p in o.data.polygons]
tree = BVHTree.FromPolygons(V, Fc); hit = lambda x, y: tree.ray_cast(Vector((x, y, 0.3)), Vector((0, 0, -1)))
scal = mat('scallion', (0.2, 0.4, 0.05), 0.32, **{'Subsurface Weight': 0.25, 'Subsurface Scale': 0.002, 'Coat Weight': 0.25, 'Coat Roughness': 0.12}); ramp_by(scal, attr(scal, 'tone'), [(0, (0.60, 0.72, 0.30)), (0.35, (0.27, 0.46, 0.075)), (0.7, (0.085, 0.245, 0.022)), (1, (0.035, 0.135, 0.012))])
def ring(x, y, r, seed):
    q = np.random.RandomState(seed); h = q.uniform(0.0014, 0.0032); sq = q.uniform(0.62, 1.0); base_t = q.uniform(0.25, 0.85); p0, nrm = hit(x, y)[:2]
    if p0 is None: return
    nrm = (nrm * 0.6 + Vector((q.uniform(-.5, .5), q.uniform(-.5, .5), 0.7))).normalized(); M = np.array((nrm.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), q.uniform(0, 6.28))).to_matrix())
    for lay, (ro, th_) in enumerate(((1.0, 0.16), (0.74, 0.12)) if r > 0.0026 else ((1.0, 0.2),)):
        u = np.linspace(0, math.tau, 44, endpoint=False); wob = 1 + 0.07 * np.sin(2 * u + seed) + 0.04 * np.sin(3 * u + lay); prof = [(1, -.5), (1.02, 0), (1, .5), (1 - th_ * .5, .58), (1 - th_, .5), (1 - th_, -.5), (1 - th_ * .5, -.58)]
        P, T = [], []
        for a_, b_ in prof: P.append(np.stack([np.cos(u) * r * ro * a_ * wob, np.sin(u) * r * ro * a_ * wob * sq, np.full_like(u, b_ * h) + 0.0003 * np.sin(2 * u + seed * 2) + lay * 0.0003], 1)); T.append(np.full(len(u), base_t + (0.15 if a_ > 0.99 else -0.3) - 0.2 * lay))
        P = np.concatenate(P) @ M.T + np.array(p0) + np.array(nrm) * h * 0.35; N_ = len(u); i = np.arange(len(prof) * N_).reshape(len(prof), N_); j = np.roll(i, -1, 0); F_ = np.stack([i, np.roll(i, -1, 1), np.roll(j, -1, 1), j], -1).reshape(-1, 4); npmesh('scallion', P, F_, scal, dict(tone=np.clip(np.concatenate(T), 0, 1)))
c_ = 0
while c_ < 44:
    b = rg.uniform(0, math.tau); q_ = 0.030 * abs(rg.randn()) if c_ < 32 else 0.07 * math.sqrt(rg.rand()); x, y = YOG[0] - 0.012 + q_ * math.cos(b), YOG[1] - 0.012 + q_ * math.sin(b)
    if math.hypot(x, y) < R0 - 0.007: ring(x, y, rg.uniform(0.0019, 0.0042), 300 + c_); c_ += 1
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); sp = bpy.context.object.data; bpy.data.objects.remove(bpy.context.object); sp.materials.append(ink)
pep, fl = mat('pepper', (0.025, 0.018, 0.012), 0.7), mat('chilli', (0.42, 0.035, 0.008), 0.4)
for k in range(260):
    b, q_ = rg.uniform(0, math.tau), R0 * 0.95 * math.sqrt(rg.rand())
    if k < 90: q_ = YOG[2] * math.sqrt(rg.rand())
    x, y = q_ * math.cos(b) + (YOG[0] if k < 90 else 0), q_ * math.sin(b) + (YOG[1] if k < 90 else 0); h = hit(x, y)
    if h[0] is None: continue
    o = bpy.data.objects.new('speck', sp); scene.collection.objects.link(o); o.location = h[0]; s_ = rg.uniform(0.00018, 0.00055); o.scale = (s_, s_ * rg.uniform(0.6, 1.3), s_ * 0.6); o.rotation_euler = rg.uniform(0, 6, 3); o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = pep if k % 5 < 3 else fl

# ---- the bowl, a cloth, a wooden table, window light from behind ----
glaze = speckled(smudged(bumpy(mat('dark glaze', (0.05, 0.07, 0.09), 0.25, **{'Coat Weight': 0.4, 'Coat Roughness': 0.1}), 'ShaderNodeTexNoise', 60, 0.10, 0.002), 0.18, 0.36, 20), (0.036, 0.055, 0.072), (0.16, 0.13, 0.10), 260, 0.30)
lathe('bowl', [(0, 0.003), (0.036, 0.003), (0.039, 0), (0.044, 0), (0.046, 0.005), (0.066, 0.020), (0.081, 0.042), (0.0865, 0.062), (0.0870, 0.0655), (0.0858, 0.0672), (0.0842, 0.0660), (0.0832, 0.062), (0.078, 0.044), (0.062, 0.023), (0, 0.010)], glaze, None, 192)
wood = mat('table', (0.35, 0.22, 0.13), 0.5); nn, l = wood.node_tree.nodes, wood.node_tree.links; mp, w_ = nn.new('ShaderNodeMapping'), nn.new('ShaderNodeTexNoise'); mp.inputs['Scale'].default_value = (4, 60, 4); w_.inputs['Scale'].default_value = 1; w_.inputs['Detail'].default_value = 6; l.new(nn.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs[0]); l.new(mp.outputs[0], w_.inputs['Vector']); ramp_by(wood, w_.outputs[0], [(0.3, (0.20, 0.115, 0.060)), (0.7, (0.40, 0.265, 0.155))])
box('table', (1.8, 1.8, 0.02), (0, 0, -0.0100), wood, 0)
nx = 150; u, v = np.meshgrid(np.linspace(-0.5, 0.5, nx), np.linspace(-0.5, 0.5, nx)); W_, L2 = 0.24, 0.30; cx, cy = u * W_, v * L2; fold = 0.0045 * np.clip(np.sin(cx * 62 + 2.2 * np.sin(cy * 13)), -0.4, 1) + 0.0025 * waves2(cx, cy, 0.07, 8); ang = 0.5; zz = np.maximum(0.0012, 0.003 + fold)
linen = bumpy(mottled(mat('linen', (0.6, 0.55, 0.45), 0.92, **{'Sheen Weight': 0.3}), (0.53, 0.47, 0.37), (0.62, 0.56, 0.46), 60), 'ShaderNodeTexNoise', 1400, 0.6, 0.0006); i = np.arange(nx * nx).reshape(nx, nx)
zz = np.where(np.hypot(cx * math.cos(ang) - cy * math.sin(ang) + 0.085, cx * math.sin(ang) + cy * math.cos(ang) + 0.01) < 0.046, 0.0008, zz)
npmesh('cloth', np.stack([cx * math.cos(ang) - cy * math.sin(ang) + 0.085, cx * math.sin(ang) + cy * math.cos(ang) + 0.01, zz - 0.0005], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4), linen)

area((-0.45, 0.62, 0.50), (0, 0, 0.05), 16, 0.46, (1, 0.93, 0.83)); area((0.6, -0.35, 0.6), (0, 0, 0.05), 2.4, 0.8, (1.0, 0.95, 0.88)); world((0.80, 0.84, 0.90), 0.20)
tgt = Vector((0.004, 0.000, 0.052)); el = math.radians(float(os.environ.get('EL', 50))); cam = camera(85); cam.location = tgt + Vector((0, -math.cos(el), math.sin(el))) * 0.62; look(cam, tgt)
cam.data.sensor_fit, cam.data.sensor_width, cam.data.lens = 'HORIZONTAL', 24, float(os.environ.get('LENS', 82)); cam.data.dof.use_dof, cam.data.dof.aperture_fstop, cam.data.dof.focus_distance = True, 4.5, 0.612
scene.view_settings.exposure = float(os.environ.get('EX', 0.35))
run(lambda f: None)
