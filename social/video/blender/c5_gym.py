# C5 The gym bag. "You train hard, then eat cereal for dinner."
# Structure: a sentence of objects. Things land on a kitchen floor one at a time, heavy and even like reps, and the last word is the joke.
# Then a phone lands, face down, with its light leaking on the tiles, and the camera goes up and over to the card that lands after it.
# Three locked shots joined by one move, so most of the film is held frames: see still() at the bottom.
from c3_crisps import *
from mathutils.bvhtree import BVHTree
import json

BELT, SHAKER, TOWEL, CEREAL, PHONE, CRANE, CARD, LAST, END = 13, 26, 39, 64, 100, 126, 148, 236, 288
D = np.load(os.path.join(HERE, '..', 'out', 'c5_cache', 'gym.npz')); BAGV, BAGF, BAGR = D['bag_v'], D['bag_f'], D['bag_r']; LANDED = 12      # the towel's first touch in the cache
CX, CY = 0.178, -0.035                                                       # the cereal box


def nodes(m):
    n, l = m.node_tree.nodes, m.node_tree.links
    def M(op, a, b=0.0, c=0.0):
        x = n.new('ShaderNodeMath'); x.operation = op
        for i, v in enumerate((a, b, c)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: l.new(v, x.inputs[i])
        return x.outputs[0]
    return n, l, M
def coords(m, attribute=None):
    n, l, _ = nodes(m); sp = n.new('ShaderNodeSeparateXYZ')
    if attribute: a = n.new('ShaderNodeAttribute'); a.attribute_name = attribute; v = a.outputs['Vector']
    else: v = n.new('ShaderNodeTexCoord').outputs['Object']
    l.new(v, sp.inputs[0]); return v, sp.outputs
def bump(m, h, strength, dist):
    n, l, _ = nodes(m); b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = strength, dist; l.new(h, b.inputs['Height']); l.new(b.outputs[0], n['Principled BSDF'].inputs['Normal'])
def noisy(m, vec, scale, detail=3, stretch=(1, 1, 1)):
    n, l, _ = nodes(m); mp, t = n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise'); mp.inputs['Scale'].default_value = stretch; l.new(vec, mp.inputs[0]); l.new(mp.outputs[0], t.inputs['Vector']); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value = scale, detail; return t.outputs[0]


# ---- the kitchen: old checkered vinyl tile, cream cupboards ----
TILE, OX, OY = 0.3048, 0.0, -0.1476                                          # one dark tile sits where the card will land, a cream one behind it for the words
tile = mat('vinyl tile', (0.5, 0.5, 0.5), 0.25, **{'Coat Weight': 0.25, 'Coat Roughness': 0.08})
def _tile():
    n, l, M = nodes(tile); v, (x, y, z) = coords(tile); u = M('ADD', M('DIVIDE', x, TILE), 100.5); w = M('ADD', M('DIVIDE', M('SUBTRACT', y, OY), TILE), 100.5)
    chk = M('MODULO', M('ADD', M('FLOOR', u), M('FLOOR', w)), 2.0); idn = M('ADD', M('MULTIPLY', M('FLOOR', u), 7.31), M('MULTIPLY', M('FLOOR', w), 3.77)); fx, fy = M('FRACT', u), M('FRACT', w)
    edge = M('MINIMUM', M('MINIMUM', fx, M('SUBTRACT', 1.0, fx)), M('MINIMUM', fy, M('SUBTRACT', 1.0, fy))); gap = M('SUBTRACT', 1.0, M('MINIMUM', 1.0, M('MULTIPLY', edge, 380.0)))
    marb = M('ADD', M('MULTIPLY', noisy(tile, v, 16, 6, (1, 2.4, 1)), 0.75), M('MULTIPLY', noisy(tile, v, 130, 3), 0.25)); vary = M('MULTIPLY', M('SUBTRACT', M('FRACT', M('MULTIPLY', idn, 0.713)), 0.5), 0.10); marb = M('ADD', marb, vary)
    lt = ramp_by(tile, marb, [(0.30, (0.60, 0.53, 0.40)), (0.55, (0.72, 0.655, 0.53)), (0.75, (0.79, 0.735, 0.62))], None); dk = ramp_by(tile, marb, [(0.30, (0.018, 0.021, 0.024)), (0.58, (0.040, 0.045, 0.049)), (0.75, (0.105, 0.11, 0.11))], None)
    a, b = n.new('ShaderNodeMixRGB'), n.new('ShaderNodeMixRGB'); l.new(chk, a.inputs[0]); l.new(lt.outputs[0], a.inputs[1]); l.new(dk.outputs[0], a.inputs[2]); l.new(gap, b.inputs[0]); l.new(a.outputs[0], b.inputs[1]); b.inputs[2].default_value = (0.035, 0.030, 0.024, 1); l.new(b.outputs[0], n['Principled BSDF'].inputs['Base Color'])
    worn = noisy(tile, v, 7, 5); l.new(M('ADD', 0.13, M('MULTIPLY', worn, 0.34)), n['Principled BSDF'].inputs['Roughness']); bump(tile, M('ADD', M('MULTIPLY', gap, -1.0), M('ADD', M('MULTIPLY', noisy(tile, v, 22, 2), 0.35), M('MULTIPLY', noisy(tile, v, 600, 2), 0.03))), 0.35, 0.0009)
_tile(); box('floor', (6, 5, 0.02), (0, -0.9, -0.01), tile, 0)
paint = smudged(bumpy(mat('cupboard paint', (0.74, 0.635, 0.455), 0.42, **{'Coat Weight': 0.08}), 'ShaderNodeTexNoise', 130, 0.10, 0.0008), 0.34, 0.5, 6); brass = bumpy(mat('brass', (0.60, 0.40, 0.16), 0.30, **{'Metallic': 1.0}), 'ShaderNodeTexNoise', 90, 0.06)
WALL = 0.62; kick = mat('toe kick', (0.10, 0.085, 0.065), 0.6); box('kick', (5, 0.02, 0.10), (0, WALL + 0.07, 0.05), kick, 0); box('carcass', (5, 0.02, 1.4), (0, WALL + 0.022, 0.80), mat('gap', (0.16, 0.135, 0.10), 0.7), 0)
DW = 0.74                                                                    # cupboard doors, a wide one behind the words
for k in range(-2, 3):
    x0 = k * (DW + 0.005) + 0.0; zb, zt = 0.105, 0.90; rail = 0.065
    box('panel', (DW - 2 * rail + 0.01, 0.010, zt - zb - 2 * rail + 0.01), (x0, WALL + 0.006, (zb + zt) / 2), paint, 0)
    for sx in (-1, 1): box('stile', (rail, 0.021, zt - zb), (x0 + sx * (DW - rail) / 2, WALL, (zb + zt) / 2), paint, 0.0025)
    for z_ in (zb + rail / 2, zt - rail / 2): box('rail', (DW - 2 * rail, 0.021, rail), (x0, WALL, z_), paint, 0.0025)
    kn = lathe('knob', [(0, 0.026), (0.009, 0.0255), (0.014, 0.022), (0.0145, 0.018), (0.010, 0.013), (0.0055, 0.009), (0.0055, 0)], brass, None, 40); kn.rotation_euler = (math.pi / 2, 0, 0); kn.location = (x0 + DW / 2 - 0.033, WALL - 0.010, zt - 0.09)

# ---- the bag ----
canvas = mat('canvas', (0.02, 0.07, 0.30), 0.75, **{'Sheen Weight': 0.25, 'Sheen Roughness': 0.5, 'Specular IOR Level': 0.3})
def _canvas(m, c1, c2, scale=1700.0):
    n, l, M = nodes(m); v, (x, y, z) = coords(m, 'rest'); w = M('ADD', x, M('MULTIPLY', y, 0.37)); t = M('ADD', z, M('MULTIPLY', y, 0.93))
    a, b = M('SINE', M('MULTIPLY', w, scale)), M('SINE', M('MULTIPLY', t, scale)); wv = M('MULTIPLY_ADD', M('MULTIPLY', a, b), 0.5, 0.5); ru = noisy(m, v, 28, 5); ramp_by(m, M('ADD', M('MULTIPLY', wv, 0.35), M('MULTIPLY', ru, 0.75)), [(0.25, c1), (0.80, c2)])
    bump(m, M('ADD', wv, M('MULTIPLY', noisy(m, v, 240, 2), 0.8)), 0.5, 0.0006)
_canvas(canvas, (0.010, 0.040, 0.175), (0.030, 0.100, 0.355))
bag = npmesh('bag', BAGV, BAGF, canvas); bag.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', BAGR.astype('f4').ravel())
bm = bmesh.new(); bm.from_mesh(bag.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(bag.data); bm.free(); s_ = bag.modifiers.new('s', 'SUBSURF'); s_.levels = s_.render_levels = 1
BT = BVHTree.FromPolygons(BAGV.tolist(), BAGF.tolist()); BC = Vector(((BAGV[:, 0].min() + BAGV[:, 0].max()) / 2, (BAGV[:, 1].min() + BAGV[:, 1].max()) / 2, 0.115))


def skin(x, ang, off=0.0):
    """A point on the bag's surface: how far along it, and the angle round it (0 front, 90 top, 180 back)."""
    d = Vector((0, -math.cos(ang), math.sin(ang))); h = BT.ray_cast(Vector((x, BC.y, BC.z)) + d * 0.5, -d); p, nn = (h[0], h[1]) if h[0] else (Vector((x, BC.y, BC.z)) + d * 0.1, d)
    return p + d * off, (nn if nn.dot(d) > 0 else -nn)
def even(P, n):
    P = np.array(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, P[:, k]) for k in range(3)], 1)
def relax(P, k=8):
    P = np.array(P)
    for _ in range(k): P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    return P
def strip(name, P, side, w, m, t=0.0022, crown=0.0):
    """A flat strap along a path. side: the direction across it, per point."""
    P = np.array(P); S = np.array(side, float); S /= np.linalg.norm(S, axis=1)[:, None]; T = np.gradient(P, axis=0); N = np.cross(S, T); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; c = len(P); cols = 7; L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    pts = np.concatenate([P + S * w * (i / (cols - 1) - 0.5) + N * crown * (1 - (2 * i / (cols - 1) - 1) ** 2) for i in range(cols)]); i = np.arange(cols * c).reshape(cols, c); q = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4)
    o = npmesh(name, pts, q, m); o.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', np.stack([np.repeat(np.linspace(-w / 2, w / 2, cols), c), np.zeros(cols * c), np.tile(L_, cols)], 1).astype('f4').ravel())
    so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness, so.offset = t, 0; be = o.modifiers.new('b', 'BEVEL'); be.width, be.segments, be.limit_method = t * 0.35, 2, 'ANGLE'; return o
web = mat('webbing', (0.75, 0.72, 0.64), 0.7, **{'Sheen Weight': 0.3})
def _web(m, lo, hi):
    n, l, M = nodes(m); v, (x, y, z) = coords(m, 'rest'); zig = M('PINGPONG', M('MULTIPLY', x, 230.0), 1.0); h = M('MULTIPLY_ADD', M('SINE', M('ADD', M('MULTIPLY', z, 1900.0), M('MULTIPLY', zig, 5.0))), 0.5, 0.5); ramp_by(m, M('ADD', M('MULTIPLY', h, 0.6), M('MULTIPLY', noisy(m, v, 60, 4), 0.5)), [(0.15, lo), (0.8, hi)]); bump(m, h, 0.7, 0.0008)
_web(web, (0.42, 0.385, 0.315), (0.80, 0.765, 0.67))
SX = 0.105; HANDLE = []
for side in (0, 1):                                                          # two straps come up the sides and meet over the top as the handles
    A = lambda a: a if side == 0 else math.pi - a; up = np.radians(np.linspace(-72, 62, 90))
    legs = [[q_ for q_ in (skin(BC.x + sx * SX, A(a), 0.0022)[0] for a in up) if q_.z > 0.0045] for sx in (-1, 1)]; p0, p1 = np.array(legs[0][-1]), np.array(legs[1][-1]); d0 = np.array(legs[0][-1]) - np.array(legs[0][-8]); d0 /= np.linalg.norm(d0); d1 = np.array(legs[1][-1]) - np.array(legs[1][-8]); d1 /= np.linalg.norm(d1)
    lean = np.array([0, -0.035 if side == 0 else 0.004, 0.0]); rise = 0.105 if side == 0 else 0.128; q0, q1 = p0 + d0 * 0.03 + np.array([0.012, 0, rise]) + lean, p1 + d1 * 0.03 + np.array([-0.012, 0, rise]) + lean; t = np.linspace(0, 1, 70)[1:-1, None]; arc = (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * q0 + 3 * (1 - t) * t * t * q1 + t ** 3 * p1
    P = relax(even(np.concatenate([legs[0], arc, np.array(legs[1])[::-1]]), 260), 10); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; flat = np.array([[1.0, 0, 0]] * len(P)); out_ = np.array([0, -1.0 if side == 0 else 1.0, 0.35]); S = np.cross(T, np.tile(out_, (len(P), 1))); S *= np.sign(S @ np.array([1.0, 0, 0.0]) + 1e-6)[:, None]
    for k in range(1, len(S)):
        if S[k] @ S[k - 1] < 0: S[k] = -S[k]
    S = relax(S, 12); strip('strap', P, S, 0.032, web); HANDLE.append(P)
    if side == 0: FRONT = P
zipm = bumpy(mat('zip tape', (0.012, 0.014, 0.020), 0.8), 'ShaderNodeTexNoise', 900, 0.4, 0.0004); steel = bumpy(mat('steel', (0.62, 0.62, 0.60), 0.28, **{'Metallic': 1.0}), 'ShaderNodeTexNoise', 70, 0.06)
def zipper(P, side):
    P = relax(even(P, 150), 6); strip('zip', P, side if len(side) == len(P) else [side[0]] * len(P), 0.026, zipm, 0.0016); Q = even(P, int(np.linalg.norm(np.diff(P, axis=0), axis=1).sum() / 0.0030)); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; s = np.array(side[0], float); vs, fs = [], []; cb = [(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]
    for k, (p, t) in enumerate(zip(Q, T)):
        nn = np.cross(s, t); nn /= np.linalg.norm(nn); nn *= np.sign(nn @ np.array([0, -0.5, 1])); b0 = len(vs); off = s * 0.0009 * (1 if k % 2 else -1)
        vs += [p + off + nn * 0.0030 + t * a * 0.0009 + s * b * 0.0026 + nn * c * 0.0008 for a, b, c in cb]; fs += [[b0 + i for i in f] for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
    z = npmesh('teeth', vs, fs, steel); z.data.polygons.foreach_set('use_smooth', np.zeros(len(fs), bool)); return Q
xs = np.linspace(BAGV[:, 0].min() + 0.035, BAGV[:, 0].max() - 0.035, 90); zipper([skin(x, math.radians(93), 0.0015)[0] for x in xs], [(0, 1.0, 0.02)])
fx = np.linspace(BC.x - SX + 0.022, BC.x + SX - 0.022, 40); nz = skin(BC.x, math.radians(20))[1]; FZ = zipper([skin(x, math.radians(20), 0.0022)[0] for x in fx], [tuple(Vector((1, 0, 0)).cross(nz).normalized() * (1 if Vector((1, 0, 0)).cross(nz).z > 0 else -1))])      # a pocket between the straps
pl = box('puller', (0.008, 0.0022, 0.026), (0, 0, 0), steel, 0.001); pl.location = Vector(FZ[4]) + Vector((0.002, -0.0055, -0.014)); pl.rotation_euler = (-0.10, 0, 0.0)
cord = mat('piping', (0.010, 0.028, 0.10), 0.6)
for end in (-1, 1):                                                          # piped seams round both ends
    m_ = np.abs(BAGR[:, 0] - end * np.abs(BAGR[:, 0]).max()) < 1e-4; r_ = BAGR[m_]; p_ = BAGV[m_]; hy, hz = np.abs(BAGR[:, 1]).max(), np.abs(BAGR[:, 2]).max(); rim = (np.abs(np.abs(r_[:, 1]) - hy) < 1e-4) | (np.abs(np.abs(r_[:, 2]) - hz) < 1e-4); p_, r_ = p_[rim], r_[rim]; p_ = p_[np.argsort(np.arctan2(r_[:, 2] / hz, r_[:, 1] / hy))]
    c = bpy.data.curves.new('piping', 'CURVE'); c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', 0.0032, 4; s = c.splines.new('NURBS'); s.points.add(len(p_) - 1); s.use_cyclic_u, s.order_u = True, 4; s.points.foreach_set('co', np.concatenate([p_, np.ones((len(p_), 1))], 1).ravel()); o = bpy.data.objects.new('piping', c); scene.collection.objects.link(o); c.materials.append(cord)

# ---- the tag on the bag: only the last shot is close enough to show it, so it turns round for that one ----
k_ = int(np.argmin(np.abs(FRONT[:130, 0] + 0.054) + 2 * (FRONT[:130, 2] < 0.27))); tp = FRONT[k_]; tag_g = group(Vector(tp) + Vector((0.0, -0.012, -0.012)), (0.05, 0, 0.0)); leather = bumpy(mottled(mat('tag leather', (0.30, 0.14, 0.055), 0.5, **{'Coat Weight': 0.1}), (0.25, 0.110, 0.042), (0.36, 0.175, 0.075), 40), 'ShaderNodeTexVoronoi', 700, 0.25, 0.0006)


def rounded(w, h, r, y0, y1, name, m, parent, z0=0.0, ease=0.0008):
    ring = [(sx * (w / 2 - r) + r * math.cos(math.radians(a0 + 10 * i)), sz * (h / 2 - r) + r * math.sin(math.radians(a0 + 10 * i))) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(10)]; N = len(ring); pts, fs = [], []; lev = [(1 - ease / (w / 2), y0), (1, y0 + ease), (1, y1 - ease), (1 - ease / (w / 2), y1)]
    for k, (s, y) in enumerate(lev):
        pts += [(x * s, y, z * s + z0) for x, z in ring]
        if k: fs += [((k - 1) * N + i, (k - 1) * N + (i + 1) % N, k * N + (i + 1) % N, k * N + i) for i in range(N)]
    fs += [tuple(range(N)), tuple(3 * N + i for i in range(N))]; o = mesh(name, pts, fs, m, parent, 35); return o
TW, TH = 0.088, 0.108; rounded(TW, TH, 0.010, -0.0042, 0, 'tag', leather, tag_g, -TH / 2 - 0.013)
ys_ = min(skin(tag_g.location.x + dx, a)[0].y for dx in (-0.038, 0, 0.038) for a in np.radians(np.linspace(0, 75, 40)) if skin(tag_g.location.x + dx, a)[0].z < tag_g.location.z - 0.05 and skin(tag_g.location.x + dx, a)[0].z > tag_g.location.z - TH - 0.022)
tag_g.rotation_euler = (-math.atan2(max(0.0, tag_g.location.y - ys_ + 0.004), TH + 0.02), 0, 0)                 # it leans out over the front of the bag
lab = sheet('tag face', TW - 0.010, TH - 0.010, picture('tag face', 'c5-tag.png', 0.5, 0.1), tag_g); lab.location = (0, -0.0046, -TH / 2 - 0.013)
loop = strip('tag loop', relax(even([(0, 0.030, -0.030), (0, 0.030, 0.012), (0, 0.022, 0.021), (0, 0.004, 0.021), (0, -0.0065, 0.010), (0, -0.0060, -0.010), (0, -0.0050, -0.025)], 40), 6), [(1, 0, 0)] * 40, 0.011, leather, 0.0016); loop.parent = tag_g

# ---- a leather lifting belt, rolled up ----
belt_g = group((0, 0, 0)); hide = mat('belt leather', (0.2, 0.08, 0.03), 0.45, **{'Coat Weight': 0.15, 'Coat Roughness': 0.25}); n, l, M = nodes(hide); v, (bx, by, bz) = coords(hide, 'rest')
ramp_by(hide, M('ADD', M('MULTIPLY', noisy(hide, v, 24, 5), 0.8), M('MULTIPLY', noisy(hide, v, 300, 2), 0.2)), [(0.25, (0.115, 0.043, 0.016)), (0.55, (0.225, 0.092, 0.033)), (0.85, (0.36, 0.165, 0.065))]); smudged(hide, 0.32, 0.62, 30); bump(hide, M('ADD', noisy(hide, v, 900, 2), M('MULTIPLY', noisy(hide, v, 60, 3), 0.7)), 0.35, 0.0007)
BH, BRAD = 0.094, 0.062; th = np.linspace(0, math.tau * 2.35, 420); rad = BRAD - 0.0112 * th / math.tau; PH = math.radians(-62); path = np.stack([rad * np.cos(PH - th), rad * np.sin(PH - th), np.full_like(th, BH / 2)], 1); tail = np.array([[path[0][0] + 0.000, path[0][1], BH / 2]])
strip('belt', path, [(0, 0, 1)] * len(path), BH, hide, 0.0085).parent = belt_g
thread = mat('thread', (0.72, 0.60, 0.40), 0.7); inkb = mat('belt edge', (0.05, 0.02, 0.01), 0.5)
for z_ in (0.007, BH - 0.007):                                               # stitching along both edges
    a_ = np.arange(0, 2.6, 0.085)
    for a in a_:
        st = box('stitch', (0.0038, 0.0011, 0.0009), (0, 0, 0), thread, 0.0004); st.parent = belt_g; r_ = BRAD - 0.0112 * a / math.tau + 0.0046; st.location = (r_ * math.cos(PH - a), r_ * math.sin(PH - a), z_); st.rotation_euler = (0, 0, PH - a + math.pi / 2)
def onbelt(a, z, off): r_ = BRAD - 0.0112 * a / math.tau + 0.0045 + off; return Vector((r_ * math.cos(PH - a), r_ * math.sin(PH - a), z))
def rod(pts, r, m, parent, cyc=False):
    c = bpy.data.curves.new('rod', 'CURVE'); c.dimensions, c.bevel_depth, c.bevel_resolution = '3D', r, 5; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = cyc
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new('rod', c); scene.collection.objects.link(o); c.materials.append(m); o.parent = parent; c.splines[0].use_smooth = True; return o
A0, A1, z0, z1 = 0.16, 0.86, 0.014, BH - 0.014; fr_ = [onbelt(A0 + (A1 - A0) * t, z0, 0.0045) for t in np.linspace(0, 1, 9)] + [onbelt(A1, z0 + (z1 - z0) * t, 0.0045) for t in np.linspace(0.06, 0.94, 7)] + [onbelt(A1 + (A0 - A1) * t, z1, 0.0045) for t in np.linspace(0, 1, 9)] + [onbelt(A0, z1 + (z0 - z1) * t, 0.0045) for t in np.linspace(0.06, 0.94, 7)]; rod(fr_, 0.0033, steel, belt_g, True)
for z_ in (BH * 0.33, BH * 0.67): rod([onbelt(A0 + (A1 + 0.06 - A0) * t, z_, 0.0070 if 0.1 < t < 0.93 else 0.0050) for t in np.linspace(0, 1, 12)], 0.0024, steel, belt_g)
for a in (1.25, 1.62, 1.99, 2.36):                                           # the holes
    for z_ in (BH * 0.33, BH * 0.67):
        h = lathe('eyelet', [(0.0052, 0.0), (0.0048, 0.0011), (0.0034, 0.0011), (0.0030, 0.0001), (0, 0.0001)], steel, belt_g, 24); h.location = onbelt(a, z_, 0.0); h.rotation_mode = 'QUATERNION'; h.rotation_quaternion = (onbelt(a, z_, 1.0) - onbelt(a, z_, 0)).to_track_quat('Z', 'Y')

# ---- a shaker bottle with the last of a shake in it ----
shk = group((0, 0, 0)); cup = lets_light_through(smudged(mat('shaker plastic', (0.86, 0.90, 0.92), 0.22, **{'Transmission Weight': 0.92, 'IOR': 1.28}), 0.16, 0.34, 20), (0.80, 0.84, 0.86)); lidm = bumpy(mat('shaker lid', (0.80, 0.105, 0.035), 0.36), 'ShaderNodeTexNoise', 300, 0.05, 0.0005); dark = mat('dark plastic', (0.02, 0.022, 0.025), 0.35)
lathe('cup', [(0, 0.004), (0.030, 0.004), (0.031, 0), (0.0335, 0), (0.0345, 0.004), (0.0415, 0.150), (0.0415, 0.156), (0.0398, 0.156), (0.0395, 0.150), (0.0328, 0.006), (0, 0.006)], cup, shk, 128)
lathe('lid', [(0.0405, 0.146), (0.0445, 0.146), (0.0450, 0.148), (0.0450, 0.166), (0.0435, 0.172), (0.0385, 0.1755), (0, 0.1765)], lidm, shk, 128, lambda p, a: p * 1 if p.z > 0.167 or math.hypot(p.x, p.y) < 0.0448 else Vector((p.x * (1 + 0.010 * math.cos(44 * a)), p.y * (1 + 0.010 * math.cos(44 * a)), p.z)))
spt = lathe('spout', [(0.0155, 0.174), (0.0150, 0.187), (0.0135, 0.1885), (0, 0.1885)], dark, shk, 64); spt.location = (0, 0.016, 0); cap = box('flip cap', (0.030, 0.046, 0.007), (0, 0.006, 0.192), lidm, 0.003); cap.parent = shk
rod([(0.019 * math.cos(a), -0.030 + 0.016 * math.sin(a), 0.182 + 0.000 * a) for a in np.linspace(math.pi, math.tau, 20)] + [(0.019, -0.016, 0.178), (-0.019, -0.016, 0.178)], 0.0034, dark, shk, True)
shake = mat('shake', (0.30, 0.165, 0.085), 0.35, **{'Subsurface Weight': 0.3, 'Subsurface Scale': 0.004, 'Coat Weight': 0.2}); lathe('shake', [(0, 0.0065), (0.0322, 0.0065), (0.0344, 0.050), (0, 0.050)], shake, shk, 96)
foam = bumpy(mat('foam', (0.56, 0.38, 0.25), 0.5), 'ShaderNodeTexVoronoi', 420, 0.8, 0.0012); lathe('foam', [(0.0, 0.0535), (0.030, 0.0535), (0.0346, 0.0560), (0.0347, 0.0495), (0, 0.0495)], foam, shk, 96)
marks = mat('print', (0.06, 0.07, 0.08), 0.5)
for k in range(1, 7):
    z_ = 0.022 * k + 0.008; r_ = 0.0346 + (z_ - 0.004) / 0.146 * 0.007 + 0.0001; w_ = 0.42 if k % 2 == 0 else 0.25; wrap_label(shk, r_, z_ - 0.0006, z_ + 0.0006, marks, w_ / 2, 0.0002, 16)
    if k % 2 == 0: text(f'{k * 4} oz', 0.0095, marks, shk, (0, 0, z_ + 0.0068), ROUNDED, r_ + 0.0005, 0.048)
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=12, ring_count=8); BL = bpy.context.object; BL.scale = (0.001,) * 3; BL.hide_render = True
shk.scale = (1.06,) * 3

# ---- the towel: terry cloth ----
terry = mat('terry', (0.80, 0.78, 0.73), 0.95, **{'Sheen Weight': 0.6, 'Sheen Roughness': 0.6}); n, l, M = nodes(terry); v, (tx, ty, tz) = coords(terry, 'rest'); nub = n.new('ShaderNodeTexVoronoi'); nub.inputs['Scale'].default_value = 520; l.new(v, nub.inputs['Vector'])
band_ = lambda c, w: M('LESS_THAN', M('ABSOLUTE', M('SUBTRACT', M('ABSOLUTE', ty), c)), w); stripe = M('MAXIMUM', band_(0.196, 0.0075), M('MAXIMUM', band_(0.180, 0.0028), band_(0.212, 0.0028))); base_ = ramp_by(terry, M('ADD', M('MULTIPLY', nub.outputs[0], 0.8), M('MULTIPLY', noisy(terry, v, 50, 3), 0.3)), [(0.1, (0.86, 0.835, 0.775)), (0.9, (0.60, 0.575, 0.52))], None); mx = n.new('ShaderNodeMixRGB'); l.new(stripe, mx.inputs[0]); l.new(base_.outputs[0], mx.inputs[1]); mx.inputs[2].default_value = (0.62, 0.085, 0.035, 1); l.new(mx.outputs[0], n['Principled BSDF'].inputs['Base Color']); bump(terry, M('MULTIPLY', nub.outputs[0], M('SUBTRACT', -1.0, M('MULTIPLY', stripe, -0.7))), 1.0, 0.0022)
TWV = D['tow'].astype('f4'); towel = npmesh('towel', TWV[-1], D['tow_f'], terry); towel.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', D['tow_r'].astype('f4').ravel()); s_ = towel.modifiers.new('s', 'SUBSURF'); s_.levels = s_.render_levels = 1; s_ = towel.modifiers.new('t', 'SOLIDIFY'); s_.thickness, s_.offset = 0.0055, 0
towel.shape_key_add(name='now'); KA, KB = towel.shape_key_add(name='before'), towel.shape_key_add(name='after')

# ---- the cereal ----
BW, BD, BHT = 0.190, 0.062, 0.272; box_g = group((CX, CY, 0), (0, 0, -0.10)); gloss = 0.35; BOXPTS = [Vector((sx * BW / 2, sy * BD / 2, z)) for sx in (-1, 1) for sy in (-1, 1) for z in (0, BHT)]
front = sheet('box front', BW, BHT, picture('box front', 'c5-box-front.png', gloss, 0.25), box_g, lambda u, v: 0.0016 * math.sin(math.pi * u) * math.sin(math.pi * v)); front.location = (0, -BD / 2, BHT / 2)
side_m = picture('box side', 'c5-box-side.png', gloss, 0.25); greyb = bumpy(mat('grey board', (0.40, 0.37, 0.32), 0.9), 'ShaderNodeTexNoise', 400, 0.2, 0.0004)
for sx in (-1, 1): s = sheet('box side', BD, BHT, side_m, box_g, lambda u, v: -0.0012 * math.sin(math.pi * v)); s.rotation_euler = (0, 0, sx * math.pi / 2); s.location = (sx * BW / 2, 0, BHT / 2)
s = sheet('box back', BW, BHT, side_m, box_g); s.rotation_euler = (0, 0, math.pi); s.location = (0, BD / 2, BHT / 2)
red = mat('box red', (0.62, 0.045, 0.020), gloss, **{'Coat Weight': 0.25}); FLAPS = []
for w_, loc, rz in ((BW, (0, -BD / 2, BHT), 0), (BW, (0, BD / 2, BHT), math.pi), (BD, (-BW / 2, 0, BHT), -math.pi / 2), (BD, (BW / 2, 0, BHT), math.pi / 2)):
    h_ = 0.040 if w_ == BW else 0.030; piv = group(loc, (0, 0, rz)); piv.parent = box_g; s = sheet('flap', w_ - 0.001, h_, red, piv, lambda u, v: 0.002 * v * v, 10, 8); s.location = (0, 0, h_ / 2); s2 = sheet('flap inside', w_ - 0.001, h_, greyb, piv, lambda u, v: 0.002 * v * v, 10, 8); s2.location = (0, 0.0008, h_ / 2); FLAPS.append((piv, rz, h_))
wax = mat('wax bag', (0.86, 0.84, 0.78), 0.35, **{'Transmission Weight': 0.35, 'Subsurface Weight': 0.1}); u, v_ = np.meshgrid(np.linspace(0, math.tau, 200, endpoint=False), np.linspace(0, 1, 30)); cr = waves2(np.cos(u) * 0.08 + v_ * 0.01, np.sin(u) * 0.05 + v_ * 0.02, 0.018, 3) * 0.0022; sq = lambda c: np.sign(c) * np.abs(c) ** 0.45; rx, ry = BW / 2 - 0.006 - 0.008 * v_ ** 2, BD / 2 - 0.005 - 0.004 * v_; zt_ = BHT - 0.05 + v_ * (0.066 + 0.007 * np.sin(3 * u + 1) + 0.004 * np.sin(11 * u)); i = np.arange(6000).reshape(30, 200)
npmesh('wax bag', np.stack([rx * sq(np.cos(u)) + cr * np.cos(u), ry * sq(np.sin(u)) + cr * np.sin(u), zt_], -1).reshape(-1, 3), np.stack([i[:-1], np.roll(i, -1, 1)[:-1], np.roll(i, -1, 1)[1:], i[1:]], -1).reshape(-1, 4), wax, None, box_g)
oat = mat('cereal ring', (0.66, 0.36, 0.11), 0.55, **{'Subsurface Weight': 0.15, 'Subsurface Scale': 0.002, 'Coat Weight': 0.25, 'Coat Roughness': 0.25}); mottled(oat, (0.50, 0.235, 0.058), (0.74, 0.44, 0.155), 300); bumpy(oat, 'ShaderNodeTexNoise', 750, 0.9, 0.0012)
def ring_mesh(k):
    r = np.random.RandomState(k); N1, N2 = 48, 20; a, b = np.meshgrid(np.linspace(0, math.tau, N1, endpoint=False), np.linspace(0, math.tau, N2, endpoint=False)); P = np.stack([np.cos(a), np.sin(a), np.zeros_like(a)], -1); dr = 0.0031 * (1 + 0.10 * np.sin(2 * a + r.uniform(0, 6)) + 0.07 * np.sin(3 * a + r.uniform(0, 6))); Rm = 0.0066 * (1 + 0.05 * np.sin(2 * a + r.uniform(0, 6)))
    V = P * (Rm + dr * np.cos(b))[..., None] + np.stack([np.zeros_like(a), np.zeros_like(a), dr * 0.95 * np.sin(b)], -1); V = V.reshape(-1, 3); V *= (1 + 0.035 * waves2(V[:, 0] + V[:, 2], V[:, 1] - V[:, 2], 0.0024, k))[:, None]; i = np.arange(N1 * N2).reshape(N2, N1); j = np.roll(i, -1, 0); return V, np.stack([i, np.roll(i, -1, 1), np.roll(j, -1, 1), j], -1).reshape(-1, 4)
RM = D['rings']; RINGS = []
for k in range(RM.shape[1]):
    e = RM[-1, k, :3, 3]
    if abs(e[0]) < 0.155 and -0.63 < e[1] < -0.17 and not os.environ.get('ALLRINGS'): continue          # none end up under the words or the card
    V, F_ = ring_mesh(k); o = npmesh('ring', V, F_, oat); o.rotation_mode = 'QUATERNION'; RINGS.append((k, o))
print('rings kept', len(RINGS), flush=True)
# a few that never got far: the top of the box is full
for k in range(70):
    V, F_ = ring_mesh(k % 9); o = npmesh('ring', V, F_, oat, None, box_g); o.location = (random.uniform(-0.080, 0.080), random.uniform(-0.019, 0.019), BHT - 0.022 + random.uniform(-0.004, 0.007)); o.rotation_euler = [random.uniform(0, 6) for _ in range(3)]

# ---- the phone, face down ----
PX, PY = 0.026, -0.538; ph = group((PX, PY, 0), (0, 0, 0.42)); back = smudged(mat('phone back', (0.020, 0.023, 0.028), 0.30, **{'Coat Weight': 0.4, 'Coat Roughness': 0.12}), 0.24, 0.42, 30); rail_m = mat('phone rail', (0.20, 0.21, 0.22), 0.3, **{'Metallic': 1.0}); lens = mat('lens', (0.004, 0.005, 0.008), 0.04, **{'Coat Weight': 1.0})
def flat(w, h, r, z0, z1, nm, m, x=0, y=0, ease=0.0010): o = rounded(w, h, r, 0, z1 - z0, nm, m, ph, 0, ease); o.data.transform(Matrix.Rotation(math.pi / 2, 4, 'X')); o.data.transform(Matrix.Translation((x, y, z0))); o.data.update(); return o
flat(0.0735, 0.151, 0.012, 0.0012, 0.0092, 'phone', rail_m); flat(0.0705, 0.148, 0.0108, 0.0088, 0.0096, 'phone back', back, ease=0.0004); flat(0.034, 0.034, 0.009, 0.0094, 0.0112, 'camera plate', back, -0.0155, 0.0535)
for x_, y_ in ((-0.0235, 0.0615), (-0.0235, 0.0455), (-0.0075, 0.0535)): c_ = lathe('cam', [(0, 0.0020), (0.0050, 0.0020), (0.0054, 0.0024), (0.0066, 0.0024), (0.0068, 0)], lens, ph, 40); c_.location = (x_, y_, 0.0112)
glowm = mat('glow', (0, 0, 0), 1); GLOW = glowm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; glowm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (0.16, 1.0, 0.42, 1); flat(0.0700, 0.1475, 0.0108, 0.0004, 0.0013, 'phone light', glowm, ease=0.0002)

# ---- the card ----
CW, CH = 0.142, 0.200; CARDP = Vector((-0.002, -0.432, 0.0)); card_g = group(CARDP); cs = sheet('card', CW, CH, picture('dinner card', 'c5-card.png', 0.85, 0.0), card_g, lambda u, v: 0.0022 * (2 * u - 1) ** 2 + 0.0012 * (2 * v - 1) ** 2, thick=0.0007); cs.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.1; cs.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'X')); cs.data.update()

# ---- light: a warm lamp over the table, a window going blue ----
area((-0.95, -0.75, 1.75), (0.0, 0.05, 0.05), float(os.environ.get('KEY', 44)), 0.50, (1.0, 0.86, 0.68)); area((1.5, -1.0, 1.1), (0, 0, 0.1), 11, 1.3, (0.70, 0.83, 1.0)); area((0.2, 0.15, 2.0), (0, 0.45, 0.4), 5, 0.6, (1.0, 0.88, 0.72)); world((0.85, 0.82, 0.78), 0.22)
OVER = area((-0.55, -0.35, 0.95), CARDP, 1, 0.55, (1.0, 0.95, 0.88))
scene.view_settings.exposure = float(os.environ.get('EX', 0.30)); cam = camera(50); cam.data.dof.use_dof = True


def seat(g, pts, base, yaw, tilt, ax, h, scale=1.0):
    """Place a rigid thing: tilted by `tilt` about the floor direction `ax`, its lowest point h above the floor."""
    q = Quaternion(Vector((math.cos(ax), math.sin(ax), 0)), tilt) @ Quaternion((0, 0, 1), yaw); m = q.to_matrix(); g.rotation_euler = q.to_euler('XYZ', g.rotation_euler); g.location = (*base, h - min((m @ (p * scale)).z for p in pts))
cyl = lambda r, h, r2=None: [Vector((q * math.cos(a), q * math.sin(a), z)) for q, z in ((r, 0), (r2 or r, h)) for a in np.linspace(0, math.tau, 48, endpoint=False)]
BELTP, SHKP, PHP, CARDPTS = cyl(0.068, BH), cyl(0.0335, 0.196, 0.045), [Vector((sx * 0.0367, sy * 0.0755, z)) for sx in (-1, 1) for sy in (-1, 1) for z in (0.0004, 0.0092)], [v.co.copy() for v in cs.data.vertices]
G = 9.8 / 24 ** 2


def fall(t, bounce=0.006, n=5.0):
    """Height above the floor t frames after landing: falling before it, one small bounce after."""
    if t < 0: return -0.15 * t - 0.5 * G * t * t
    return bounce * 4 * (t / n) * (1 - t / n) if t < n else 0.0


def thing(f, at, g, pts, base, yaw, tilt0, ax0, spin, hz, damp, scale=1.0, bounce=0.006):
    t = f - at; seen = f > at - 9
    if t < 0: a, ax = tilt0 - 0.006 * t, ax0; yw = yaw - 0.05 * t * 0.4
    else: a, ax = tilt0 * math.exp(-t / damp) * abs(math.cos(math.pi * hz * t / 24)) ** 0.9, ax0 + spin * (1 - math.exp(-t / damp)); yw = yaw; a = 0 if a < 0.0015 else a
    seat(g, pts, base, yw, a, ax, fall(t, bounce=bounce), scale); return seen


WIDE, TOPV, TAGV = (1.96, 13.0, (0.022, -0.05, 0.146), 44, 8.0, 0.0), (0.765, 82.0, (0.0, -0.400, 0.0), 44, 11, 0.0), (2.14, 11.0, (0.030, 0.03, 0.215), 50, 9, -0.02)


def view(v):
    di, el, tg, ln, fs, side = v; e = math.radians(el); tg = Vector(tg); cam.data.lens = ln; cam.location = tg + Vector((side * di, -math.cos(e) * di, math.sin(e) * di)); look(cam, tg); cam.data.dof.aperture_fstop = fs


def hide(g, off):
    for o in g.children_recursive: o.hide_render = off


def state(f):
    last = f >= LAST
    if last: view(TAGV); foc = tag_g.location + Vector((0, -0.02, -0.07))
    else:
        k = smooth((f - CRANE) / (CARD + 2 - CRANE)); view(tuple(a + (b - a) * k if not isinstance(a, tuple) else tuple(Vector(a).lerp(Vector(b), k)) for a, b in zip(WIDE, TOPV))); foc = Vector((0.02, 0.0, 0.10)).lerp(CARDP, k)
    cam.data.dof.focus_distance = (foc - cam.location).dot(cam.matrix_basis.to_quaternion() @ Vector((0, 0, -1))) if False else (foc - cam.location).dot((Vector(cam.rotation_euler.to_matrix() @ Vector((0, 0, -1)))))
    hide(belt_g, not thing(f, BELT, belt_g, BELTP, (-0.182, -0.045), 0.0, 0.20, 2.4, 0.9, 3.2, 3.6, 1, 0.005))
    hide(shk, not thing(f, SHAKER, shk, SHKP, (-0.066, -0.070), 0.25, 0.24, -0.5, 3.4, 2.4, 7.0, 1.06, 0.010))
    hide(box_g, not thing(f, CEREAL, box_g, BOXPTS, (CX, CY), -0.10, 0.17, 1.4, 0.2, 3.0, 4.2, 1, 0.006))
    op = 0.25 + 0.75 * smooth((f - CEREAL) / 5) + 0.10 * math.exp(-max(0, f - CEREAL - 5) / 5) * math.sin(max(0, f - CEREAL - 5) * 1.3)
    for (piv, rz, h_), a in zip(FLAPS, (1.95, 1.55, 1.15, 1.35)): piv.rotation_euler = (a * op, 0, rz)
    hide(ph, not thing(f, PHONE, ph, PHP, (PX, PY), 0.13 + math.pi, 0.34, 0.6, 1.2, 3.0, 3.2, 1, 0.014) or last); hide(tag_g, not last)
    on = min(1, max(0, (f - PHONE - 4) / 3)) * (0 if last else 1); GLOW.default_value = 26 * on
    i = f - TOWEL + LANDED; towel.hide_render = i < 2
    for kb, j in ((KA, i - 1), (KB, i + 1), (towel.data.shape_keys.key_blocks['now'], i), (towel.data.shape_keys.key_blocks[0], i)): kb.data.foreach_set('co', TWV[min(len(TWV) - 1, max(0, j))].ravel())
    i = f - CEREAL
    for k, o in RINGS:
        m = Matrix(RM[min(len(RM) - 1, max(0, i)), k].tolist()); o.location, o.rotation_quaternion = m.translation, m.to_quaternion(); o.hide_render = i < 1
    t = f - CARD; cs.hide_render = t < -8 or last; q = min(1, max(0, (t + 8) / 8)); fl = 1 - q ** 1.6                 # it drops in flat, rides its own air, and settles
    card_g.location = CARDP + Vector((0.05 * fl, 0.10 * fl, 0.26 * fl + 0.0006)); card_g.rotation_euler = (0.30 * fl - 0.118 * (1 - fl), -0.34 * fl + 0.03 * math.exp(-max(0, t) / 2.0) * math.sin(max(0, t) * 1.9), 0.25 * fl - 0.035)
    if t >= 0: card_g.location.z = 0.0006 - min((card_g.rotation_euler.to_matrix() @ p).z for p in CARDPTS)
    OVER.data.energy = 9.0 * smooth((f - CRANE) / 20); OVER.hide_render = f < CRANE or last


MOVING = [belt_g, shk, box_g, ph, card_g, cam] + [o for _, o in RINGS]
def still(f):
    """The frame that stands for f: most of the film is held."""
    if f < BELT - 8: return 0
    for a, b in ((BELT + 13 if SHAKER - BELT > 21 else END, SHAKER - 8), (PHONE + 12, CRANE), (CARD + 10, LAST), (LAST, END)):
        if a <= f < b: return a
    return f


def pose(f):
    for o in MOVING: o.animation_data_clear()
    sk = towel.data.shape_keys; sk.animation_data_clear(); cut = (f >= LAST)
    for g in (f - 1, f + 1, f):
        state(f if g < 0 or (g >= LAST) != cut else g)
        for o in MOVING: o.keyframe_insert('location', frame=g); o.keyframe_insert('rotation_quaternion' if o.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=g)
    for g, a, b in ((f - 1, 1, 0), (f, 0, 0), (f + 1, 0, 1)): KA.value, KB.value = a, b; KA.keyframe_insert('value', frame=g); KB.keyframe_insert('value', frame=g)
    for act in [o.animation_data.action for o in MOVING] + [sk.animation_data.action]:
        for fc in (act.fcurves if hasattr(act, 'fcurves') else [c for la in act.layers for s in la.strips for b in s.channelbags for c in b.fcurves]):
            for p in fc.keyframe_points: p.interpolation = 'LINEAR'
    scene.frame_set(f); scene.render.use_motion_blur = f < LAST; scene.render.motion_blur_shutter = 0.5


if __name__ == '__main__':
    if args.frames == 'list': json.dump([still(f) for f in range(END)], open(os.path.join(HERE, '..', 'src', 'c5held.json'), 'w')); print('LIST', ','.join(str(f) for f in sorted({still(f) for f in range(END)})), flush=True); os._exit(0)
    run(pose)
