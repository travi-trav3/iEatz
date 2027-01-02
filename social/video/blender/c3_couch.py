# C3 The couch. "You both said there is nothing to eat."
# Structure: a rally. Two lines of dialogue go left, right, left, right across a couch, and an empty bowl slides with them.
# Then the phone between them lights up, the bowl stops, and by that light a snack card lands. The bowl comes back full.
from c3_apple import *


L1, L2, L3, L4, LIT, CARD, LAST, END = 14, 42, 70, 94, 116, 186, 282, 336          # the four lines, the phone, the card, the way to the bowl, the end
CACHE = os.path.join(HERE, '..', 'out', 'c3_cache'); D = np.load(os.path.join(CACHE, 'couch.npz'))

# ---- corduroy: the ribs follow the cloth's own flat coordinates, so they bend with every dent ----
def corduroy(name, lo, hi, wale=0.0085):
    m = mat(name, hi, 0.88, **{'Sheen Weight': 0.35, 'Sheen Roughness': 0.45, 'Specular IOR Level': 0.2}); n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']; b.inputs['Sheen Tint'].default_value = (*[min(1, c * 2.2) for c in hi], 1)
    rest = n.new('ShaderNodeAttribute'); rest.attribute_name = 'rest'; sp = n.new('ShaderNodeSeparateXYZ'); l.new(rest.outputs['Vector'], sp.inputs[0])
    def M(op, a, c=0.0, d=0.0):
        x = n.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, c, d)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: l.new(v, x.inputs[i])
        return x.outputs[0]
    def noise_at(sx, sy, sz, detail=3):
        mp, t = n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise'); mp.inputs['Scale'].default_value = (sx, sy, sz); t.inputs['Scale'].default_value = 1; t.inputs['Detail'].default_value = detail; l.new(rest.outputs['Vector'], mp.inputs['Vector']); l.new(mp.outputs[0], t.inputs['Vector']); return t.outputs[0]
    wob = M('MULTIPLY', noise_at(60, 9, 9), 0.10)
    rib = M('POWER', M('ABSOLUTE', M('SINE', M('MULTIPLY', M('ADD', M('DIVIDE', sp.outputs[0], wale), wob), math.pi))), 0.55)
    tuft, worn, lint = noise_at(700, 330, 330), noise_at(7, 7, 7, 5), noise_at(2600, 2600, 2600, 1)
    f = M('ADD', M('MULTIPLY', rib, 0.62), M('ADD', M('MULTIPLY', tuft, 0.28), M('MULTIPLY', worn, 0.30)))
    r = ramp_by(m, f, [(0.22, tuple(c * 0.30 for c in lo)), (0.62, lo), (1.0, hi)])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.9, 0.0016
    l.new(M('ADD', rib, M('ADD', M('MULTIPLY', tuft, 0.30), M('MULTIPLY', lint, 0.12))), bp.inputs['Height']); l.new(bp.outputs[0], b.inputs['Normal']); return m


rust = corduroy('rust corduroy', (0.190, 0.058, 0.024), (0.345, 0.122, 0.052))


def soft(name, key, material, levels=1, seam=None):
    v, f, r = D[key + '_v'], D[key + '_f'], D[key + '_r']; o = npmesh(name, v, f, material)
    o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', r.astype('f4').ravel())
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if levels: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = levels
    return o


def piping(key, which, r0=0.0042):
    """A corded seam along an edge of the cushion."""
    v, r = D[key + '_v'], D[key + '_r']; H = np.abs(r).max(0); hx, hy, hz = H; near = lambda a, b: np.abs(a - b) < 1e-4
    runs = dict(seat=[near(r[:, 1], -hy) & near(r[:, 2], hz)], back=[near(r[:, 1], -hy) & near(r[:, 2], hz), near(r[:, 1], -hy) & near(r[:, 2], -hz), near(r[:, 1], -hy) & near(r[:, 0], -hx), near(r[:, 1], -hy) & near(r[:, 0], hx)])[which]
    for m in runs:
        p, q = v[m], r[m]; ax = int(np.ptp(q, axis=0).argmax()); p = p[np.argsort(q[:, ax])]; c = bpy.data.curves.new('piping', 'CURVE'); c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', r0, 4; s = c.splines.new('NURBS'); s.points.add(len(p) - 1); s.order_u, s.use_endpoint_u = 4, True; s.points.foreach_set('co', np.concatenate([p, np.ones((len(p), 1))], 1).ravel())
        o = bpy.data.objects.new('piping', c); scene.collection.objects.link(o); c.materials.append(cord)


cord = bumpy(mottled(mat('cord', (0.24, 0.075, 0.025), 0.85, **{'Sheen Weight': 0.3}), (0.19, 0.055, 0.018), (0.31, 0.10, 0.033), 160), 'ShaderNodeTexNoise', 500, 0.5, 0.0008)
seat = soft('seat', 'seat', rust); piping('seat', 'seat'); backs = [soft(f'back{k}', f'back{k}', rust) for k in (0,)]; [piping(f'back{k}', 'back') for k in (0,)]
box('couch base', (2.3, 0.80, 0.24), (0, -0.19, -0.285), cord, 0.02); box('couch back', (2.4, 0.16, 0.90), (0, 0.33, -0.06), cord, 0.05)
wallm = bumpy(mottled(mat('wall', (0.10, 0.155, 0.16), 0.9), (0.085, 0.135, 0.142), (0.115, 0.172, 0.176), 3), 'ShaderNodeTexNoise', 90, 0.25, 0.002); box('wall', (5, 0.02, 4), (0, 0.62, 0.6), wallm, 0)
floor = mottled(mat('rug', (0.20, 0.17, 0.14), 0.95), (0.15, 0.13, 0.11), (0.24, 0.21, 0.17), 30); box('floor', (6, 4, 0.02), (0, -1.0, -0.47), floor, 0)

# ---- the throw, with the label sewn on ----
wool = mat('wool', (0.66, 0.58, 0.45), 0.9, **{'Sheen Weight': 0.5, 'Sheen Roughness': 0.5})
def _wool():
    n, l = wool.node_tree.nodes, wool.node_tree.links; rest = n.new('ShaderNodeAttribute'); rest.attribute_name = 'rest'; hs = []
    for rot, sc in ((0.9, 150), (-0.9, 150)):                                  # herringbone-like twist of thick yarn
        mp, w = n.new('ShaderNodeMapping'), n.new('ShaderNodeTexWave'); mp.inputs['Rotation'].default_value = (0, 0, rot); l.new(rest.outputs['Vector'], mp.inputs['Vector']); l.new(mp.outputs[0], w.inputs['Vector']); w.inputs['Scale'].default_value = sc / 3.2; w.inputs['Distortion'].default_value = 0.6; w.inputs['Detail'].default_value = 2; w.inputs['Detail Scale'].default_value = 6; hs.append(w.outputs[1])
    mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; l.new(hs[0], mul.inputs[0]); l.new(hs[1], mul.inputs[1]); t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = 420; l.new(rest.outputs['Vector'], t.inputs['Vector'])
    a = n.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = 0.5; l.new(t.outputs[0], a.inputs[0]); l.new(mul.outputs[0], a.inputs[2])
    r1 = ramp_by(wool, a.outputs[0], [(0.15, (0.30, 0.235, 0.155)), (0.55, (0.57, 0.475, 0.345)), (1.0, (0.70, 0.60, 0.455))], None); r2 = ramp_by(wool, a.outputs[0], [(0.15, (0.010, 0.030, 0.034)), (1.0, (0.045, 0.105, 0.110))], None)
    sx = n.new('ShaderNodeSeparateXYZ'); l.new(rest.outputs['Vector'], sx.inputs[0]); mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -0.43, 0.43; l.new(sx.outputs[0], mr.inputs['Value']); st = n.new('ShaderNodeValToRGB'); st.color_ramp.interpolation = 'CONSTANT'; e = st.color_ramp.elements; stops = [(0, 0), (0.030, 1), (0.046, 0), (0.060, 1), (0.066, 0), (0.40, 1), (0.416, 0), (0.430, 1), (0.436, 0), (0.450, 1), (0.466, 0), (0.80, 1), (0.816, 0), (0.83, 1), (0.836, 0)]
    while len(e) < len(stops): e.new(0.5)
    for el, (p_, c_) in zip(e, stops): el.position, el.color = p_, (c_, c_, c_, 1)
    l.new(mr.outputs[0], st.inputs[0]); mc = n.new('ShaderNodeMixRGB'); l.new(st.outputs[0], mc.inputs[0]); l.new(r1.outputs[0], mc.inputs[1]); l.new(r2.outputs[0], mc.inputs[2]); l.new(mc.outputs[0], n['Principled BSDF'].inputs['Base Color']); b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = 0.8, 0.0016; l.new(a.outputs[0], b.inputs['Height']); l.new(b.outputs[0], n['Principled BSDF'].inputs['Normal'])
_wool()
throw = soft('throw', 'throw', wool, 1); so = throw.modifiers.new('t', 'SOLIDIFY'); so.thickness, so.offset = 0.007, 0
tn = D['throw_n']; TV = D['throw_v'].reshape(tn[1], tn[0], 3); TR = D['throw_r'].reshape(tn[1], tn[0], 3)


def on_throw(x, y):
    """A point and a normal on the throw, by its flat coordinates."""
    i, j = (x - TR[0, 0, 0]) / (TR[0, 1, 0] - TR[0, 0, 0]), (y - TR[0, 0, 1]) / (TR[1, 0, 1] - TR[0, 0, 1]); i0, j0 = min(tn[0] - 2, max(0, int(i))), min(tn[1] - 2, max(0, int(j))); u, v = i - i0, j - j0
    a, b, c, d = TV[j0, i0], TV[j0, i0 + 1], TV[j0 + 1, i0], TV[j0 + 1, i0 + 1]; p = a * (1 - u) * (1 - v) + b * u * (1 - v) + c * (1 - u) * v + d * u * v; n_ = np.cross((b - a) * (1 - v) + (d - c) * v, (c - a) * (1 - u) + (d - b) * u); return p, n_ / np.linalg.norm(n_)


LBX, LBY, LBW, LBH = [float(v) for v in os.environ.get('LB', '-0.285,0.143,0.150,0.070').split(',')]
lab = bumpy(picture('woven label', 'c3-label.png', 0.85), 'ShaderNodeTexNoise', 900, 0.5, 0.0005); nx, ny = 40, 20; pts, fs, uv = [], [], []
for j in range(ny + 1):
    for i in range(nx + 1):
        u, v = i / nx, j / ny; p, n_ = on_throw(LBX + (u - 0.5) * LBW, LBY + (v - 0.5) * LBH); n_ = n_ if n_[1] < 0 or n_[2] > 0.5 else -n_; pts.append((p + n_ * (0.0040 + 0.0012 * math.sin(math.pi * u) * math.sin(math.pi * v))).tolist()); uv.append((u, v))
        if i and j: q = j * (nx + 1) + i; fs.append((q - nx - 2, q - nx - 1, q, q - 1))
me = bpy.data.meshes.new('label'); me.from_pydata(pts, [], fs); ly_ = me.uv_layers.new(name='UVMap')
for lp in me.loops: ly_.data[lp.index].uv = uv[lp.vertex_index]
me.materials.append(lab); me.polygons.foreach_set('use_smooth', np.ones(len(fs), bool)); label = bpy.data.objects.new('label', me); scene.collection.objects.link(label); label.modifiers.new('t', 'SOLIDIFY').thickness = 0.0006
LABEL = np.array(pts).mean(0)
bpy.context.view_layer.update()

from mathutils.bvhtree import BVHTree
ST = BVHTree.FromPolygons(D['seat_v'].tolist(), D['seat_f'].tolist())
def ground(x, y): return ST.ray_cast(Vector((x, y, 0.5)), Vector((0, 0, -1)))[0].z

# ---- the bowl, empty, then full ----
BY, BR = -0.375, 0.098
bprof = [(0, 0.004), (0.036, 0.004), (0.039, 0), (0.044, 0), (0.046, 0.006), (0.072, 0.024), (0.091, 0.050), (BR, 0.074), (0.0965, 0.0765), (0.0945, 0.0750), (0.087, 0.050), (0.068, 0.028), (0.040, 0.0125), (0, 0.011)]
bowl_g = group((0, BY, 0)); bowl = lathe('bowl', bprof, ceramic, bowl_g, 160)
pc = os.path.join(CACHE, 'bowl.json'); N_ = 58
if not os.path.exists(pc):
    bt = lathe('bt', bprof, ceramic, None, 96); w = lathe('bw', [(0.0965, 0.074), (0.0975, 0.115), (0.11, 0.8)], ceramic, None, 64)
    def mk():
        o_ = []
        for i in range(N_):
            o = crisp(i + 61, 0.066); rr = random.uniform(0, 0.040); a = random.uniform(0, 6.28); o.location = (rr * math.cos(a), rr * math.sin(a), 0.07 + 0.009 * i); o.rotation_euler = [random.uniform(0, 6.28) for _ in range(3)]; o_.append(o)
        return o_
    done = drop(mk, [bt, w], 240); json.dump([[list(r) for r in o.matrix_world] for o in done], open(pc, 'w')); [bpy.data.objects.remove(o) for o in [bt, w] + done]
fill = []
for i, m_ in enumerate(json.load(open(pc))):
    o = crisp(i + 61, 0.066); o.parent = bowl_g; o.matrix_basis = Matrix(m_)
    if o.matrix_basis.translation.xy.length < 0.13 and o.matrix_basis.translation.z > 0: fill.append(o)
    else: o.hide_render = True
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1); sp = bpy.context.object.data; sp.materials.append(crisp_m); bpy.data.objects.remove(bpy.context.object); crumbs = []
for k in range(26):                                                            # the last of something, at the bottom of the empty bowl
    a, r = random.uniform(0, 6.28), 0.046 * math.sqrt(random.random()); o = bpy.data.objects.new('crumb', sp); scene.collection.objects.link(o); o.parent = bowl_g; o.location = (r * math.cos(a), r * math.sin(a), 0.0125 + max(0, r - 0.040) * 0.55); s = random.uniform(0.0006, 0.0021); o.scale = (s, s * 0.8, s * 0.55); o.rotation_euler = (a, a * 2, a * 3); crumbs.append(o)


DIPX, DIPY = 0.160, -0.352; dip_g = group((DIPX, DIPY, 0), (0, 0, 0.5)); lathe('dip', DIP, ceramic, dip_g, 128)
_y, _t, _o = apple_dip(); cook(1.0, 0.38)
for o in [_y, _o] + _t: mw = o.matrix_world.copy(); o.parent = dip_g; o.matrix_basis = mw
dip_g.scale = (1.42,) * 3; OFF = [o for o in dip_g.children if o.hide_render]
dip_g.location.z = ground(DIPX, DIPY) - 0.001; e_ = 0.03; dip_g.rotation_euler = (math.atan((ground(DIPX, DIPY + e_) - ground(DIPX, DIPY - e_)) / (2 * e_)), -math.atan((ground(DIPX + e_, DIPY) - ground(DIPX - e_, DIPY)) / (2 * e_)), 0.3)


def seat_bowl(x, yaw):
    """Set the bowl on the cushion: lean with the slope, then rest on the highest point it touches, pressed in a little."""
    z = lambda dx, dy: ground(x + dx, BY + dy); r = 0.060; sx, sy = (z(r, 0) - z(-r, 0)) / (2 * r), (z(0, r) - z(0, -r)) / (2 * r)
    bowl_g.rotation_euler = (math.atan(sy) * 0.6, -math.atan(sx) * 0.6, yaw); m = bowl_g.rotation_euler.to_matrix(); lift = -9
    for r_, h in ((0, 0.004), (0.040, 0), (0.046, 0.006), (0.059, 0.015), (0.072, 0.024), (0.082, 0.037), (0.091, 0.050), (BR, 0.074)):
        for k in range(24 if r_ else 1): p = m @ Vector((r_ * math.cos(k * 0.2618), r_ * math.sin(k * 0.2618), h)); lift = max(lift, z(p.x, p.y) - p.z)
    bowl_g.location = (x, BY, lift - 0.004)


# ---- the phone: no screen content, only light ----
PX, PY = -0.022, -0.150; ph = group((PX, PY, 0), (0, 0, 0.16)); body_m = mat('phone', (0.012, 0.013, 0.015), 0.25, **{'Metallic': 0.6}); pw, pl, pt = 0.074, 0.152, 0.0082
def slab(w, l, r, t, z0, name, m, ease=0.0012):
    ring = []
    for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(13): a = math.radians(a0 + 7.5 * i); ring.append((sx * (w / 2 - r), sy * (l / 2 - r), math.cos(a), math.sin(a)))
    N = len(ring); pts, fs = [], []; lev = [(-ease, z0), (0, z0 + ease), (0, z0 + t - ease), (-ease, z0 + t)] if ease else [(0, z0), (0, z0 + t)]
    for k, (o_, z) in enumerate(lev):
        pts += [(cx + (r + o_) * c, cy + (r + o_) * s, z) for cx, cy, c, s in ring]
        if k: fs += [((k - 1) * N + i, (k - 1) * N + (i + 1) % N, k * N + (i + 1) % N, k * N + i) for i in range(N)]
    fs += [tuple(range(N))[::-1], tuple((len(lev) - 1) * N + i for i in range(N))]; return mesh(name, pts, fs, m, ph, 30)
slab(pw, pl, 0.011, pt, 0, 'phone', body_m)
glassm = mat('screen', (0.006, 0.007, 0.008), 0.42, **{'Specular IOR Level': 0.3}); n, l = glassm.node_tree.nodes, glassm.node_tree.links
g_ = n.new('ShaderNodeTexGradient'); sc_ = n.new('ShaderNodeMapping'); sc_.inputs['Rotation'].default_value = (0, 0, -1.25); sc_.inputs['Scale'].default_value = (7.5, 7.5, 1); sc_.inputs['Location'].default_value = (0.5, 0.5, 0); l.new(n.new('ShaderNodeTexCoord').outputs['Object'], sc_.inputs['Vector']); l.new(sc_.outputs[0], g_.inputs['Vector'])
rr_ = ramp_by(glassm, g_.outputs[0], [(0.05, (0.10, 0.50, 0.24)), (0.5, (0.45, 0.85, 0.52)), (1.0, (1.0, 0.86, 0.52))], None); l.new(rr_.outputs[0], n['Principled BSDF'].inputs['Emission Color']); GLOW = n['Principled BSDF'].inputs['Emission Strength']
slab(pw - 0.005, pl - 0.005, 0.009, 0.0004, pt + 0.0001, 'screen', glassm, 0)
zz = [ground(PX + dx, PY + dy) for dx in (-0.03, 0, 0.03) for dy in (-0.07, 0, 0.07)]; ph.location.z = float(np.median(zz)) + 0.001; ph.rotation_euler = (math.atan2(ground(PX, PY + 0.07) - ground(PX, PY - 0.07), 0.14), 0, 0.16)
PL = area((PX, PY, ph.location.z + 0.014), (PX, PY + 0.02, 1), 1, 0.07, (1, 0.95, 0.80), 0.145); PL.rotation_euler = (math.pi, 0, -0.16); PL.data.cycles.is_caustics_light = False if hasattr(PL.data, 'cycles') and hasattr(PL.data.cycles, 'is_caustics_light') else None
PL.visible_camera = False

# ---- the card ----
CW, CH = 0.138, 0.198; face_y = lambda z: min(D[f'back{k}_v'][(np.abs(D[f'back{k}_v'][:, 2] - z) < 0.02) & (np.abs(D[f'back{k}_v'][:, 0]) < 0.11), 1].min() for k in (0,))
card_g = group((0, 0, 0)); cs = sheet('card', CW, CH, picture('snack card', 'c3-card.png', 0.7, 0.0, 0.24), card_g, lambda u, v: 0.0020 * (2 * u - 1) ** 2, thick=0.0006); cs.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.2; cs.location = (0, 0, CH / 2)
yt = face_y(0.17); yb = yt - 0.050; zb = ph.location.z + 0.0095; LEAN = math.atan2(yt - yb, 0.18); HOME = Vector((0.0, yb - 0.003, zb)); CARDMID = HOME + Vector((0, math.sin(LEAN) * CH / 2, math.cos(LEAN) * CH / 2))
print('card', HOME[:], 'lean', math.degrees(LEAN), 'label', LABEL, 'phone', ph.location[:], 'throw', D['throw_v'].min(0), D['throw_v'].max(0), flush=True)

# ---- light: a television nobody is watching, a lamp off to the right ----
TVL = area((-0.25, -2.6, 0.35), (0, 0, 0.15), 1, 1.1, (0.50, 0.70, 1.0), 0.62)
area((1.45, -0.25, 0.62), (0.0, -0.1, 0.05), 13.0, 0.26, (1.0, 0.62, 0.30)); area((1.1, 0.35, 1.25), (0.2, 0.62, 0.9), 3.0, 0.35, (1.0, 0.64, 0.34)); area((-1.5, -0.8, 1.6), (0, 0, 0.1), 2.0, 1.2, (0.55, 0.68, 0.95))
world((0.35, 0.45, 0.65), 0.05); scene.view_settings.exposure = 0.58
WARM = area((0.45, -1.1, 0.75), (0.05, -0.45, 0), 1, 0.35, (1.0, 0.88, 0.74))           # comes up only for the full bowl and the label
KEYL = area((-0.34, -0.75, 0.50), CARDMID, 1, 0.45, (1.0, 0.93, 0.82))                # a soft light that comes up as the card lands, so the food on it reads
cam = camera(50); cam.data.dof.use_dof = True
rl = np.random.RandomState(7); CUTS = [0]
while CUTS[-1] < END: CUTS.append(CUTS[-1] + int(rl.randint(8, 22)))
LO, HI = 0.50, 1.12; LV = rl.uniform(0, 1, len(CUTS))                         # every cut on the television changes the light: 0 dim, 1 bright
TV = [float(LV[max(k_ for k_, c in enumerate(CUTS) if c <= f)]) for f in range(END)]; json.dump([round(v, 3) for v in TV], open(os.path.join(HERE, '..', 'src', 'c3tv.json'), 'w'))
# Three shots hold still. Each is rendered twice, television dim and bright, and the edit blends the two: 900 901 the opening, 910 911 the card, 920 921 the full bowl.
HELD = {900: 0, 910: CARD + 14, 920: LAST + 10}

# distance, elevation, target, f-stop
A0, A1, A2 = (0, 0.02, 0.165), (0, 0.0, 0.155), (0, -0.01, 0.140)
B0, B1 = (0.0, CARDMID.y, CARDMID.z + 0.012), (0.0, CARDMID.y, CARDMID.z + 0.008); Z0 = (0.050, -0.420, 0.024); FZ = Vector((0.03, -0.45, 0.03))
KEYS = [(0, 4.15, 35, A0, 5.6), (L1 - 2, 4.15, 35, A0, 5.6), (LIT, 3.85, 35, A1, 5.6), (CARD - 20, 3.2, 33, A2, 5.6), (CARD + 2, 0.83, 25, B0, 9), (LAST - 1, 0.83, 25, B0, 9), (LAST, 1.36, 42, Z0, 8), (END, 1.36, 42, Z0, 8)]        # a cut at LAST: some minutes later


def bowl_x(f):
    if f >= LAST: return -0.022
    a, x = 0.0, 0.0
    for at, to, d in ((L1, 0.19, 15), (L2, -0.19, 15), (L3, 0.19, 12), (L4, -0.19, 30)):
        if f >= at + 3:
            if at == L4: x = a + (0.105 - a) * min(1, (f - at - 3) / (LIT - L4 - 3)) ** 0.85        # the phone lights and it stops where it is: short of the other side
            else: x = a + (to - a) * (1 - (1 - min(1, (f - at - 3) / d)) ** 2.2)
        a = to
    return x


def state(f, lv=None):
    for a, b in zip(KEYS, KEYS[1:]):
        if f <= b[0]: k = smooth((f - a[0]) / (b[0] - a[0])); break
    mx = lambda p, q: p + (q - p) * k
    di, el, tg = mx(a[1], b[1]), math.radians(mx(a[2], b[2])), Vector(a[3]).lerp(Vector(b[3]), k); cam.location = tg + Vector((0, -math.cos(el), math.sin(el))) * di; look(cam, tg)
    cam.data.dof.aperture_fstop = mx(a[4], b[4]); fo = lambda K: Vector((0, -0.25, 0.05)) if K[1] > 3 else CARDMID if K[2] == 25 else FZ; foc = fo(a).lerp(fo(b), k); cam.data.dof.focus_distance = (foc - cam.location).dot((tg - cam.location).normalized())
    x = bowl_x(f); seat_bowl(x, 0.6 - x * 7); full = f >= LAST
    for o in fill: o.hide_render = not full
    for o in crumbs: o.hide_render = full
    label.hide_render = not full
    for o in ph.children: o.hide_render = full
    for o in dip_g.children: o.hide_render = not full or o in OFF
    on = 0 if f < LIT else min(1, (f - LIT + 1) / 3); GLOW.default_value = 0.62 * on; PL.data.energy = 0.9 * on * (1 - smooth((f - CARD + 22) / 20)); PL.hide_render = on == 0 or f >= CARD - 2
    lv = TV[f] if lv is None else lv; dim = 0.55 if full else 1 - 0.72 * smooth((f - LIT) / 14); TVL.data.energy = 60 * (LO + (HI - LO) * lv) * dim; TVL.data.color = (0.46 + 0.12 * lv, 0.68 + 0.05 * lv, 1.0)
    WARM.data.energy = 11.0; WARM.hide_render = not full
    KEYL.data.energy = 2.1 * smooth((f - CARD + 9) / 12); KEYL.hide_render = f < CARD - 8 or full
    k = min(1, max(0, (f - CARD + 9) / 9)); cs.hide_render = f < CARD - 9 or full; t = max(0, f - CARD) / 24; fall = (1 - k ** 1.8); card_g.location = HOME + Vector((0.03 * fall, -0.10 * fall, 0.34 * fall)); card_g.rotation_euler = (-LEAN + 0.30 * fall + 0.035 * math.exp(-t * 11) * math.sin(t * 38), 0, 0.10 * fall + 0.022)


MOVING = [bowl_g, card_g, cam]; scene.render.motion_blur_shutter = 0.5


def pose(f):
    for o in MOVING: o.animation_data_clear()
    held, lv = f >= 900, (f % 10 if f >= 900 else None); f = HELD[f // 10 * 10] if held else f
    for g in (f - 1, f + 1, f):
        state(f if held or g < 0 or g >= END or (g >= LAST) != (f >= LAST) else g, lv)
        for o in MOVING: o.keyframe_insert('location', frame=g); o.keyframe_insert('rotation_euler', frame=g)
    scene.frame_set(f); scene.render.use_motion_blur = f >= L1 and not held


if __name__ == '__main__': run(pose)
