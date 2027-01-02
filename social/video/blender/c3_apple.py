# The dip for C3, revised Jan 2 2027 (F-037, F-038): apple pie dip. Diced apple cooked in honey butter and cinnamon, over yogurt.
# Shared by the counter shot (c3_counter.py) and the bowl on the couch (c3_couch.py).
from c3_crisps import *
import json
CACHE = os.path.join(HERE, '..', 'out', 'c3_cache'); os.makedirs(CACHE, exist_ok=True)

BEV = []
COOKS = []                                                                    # every value node that says how cooked the apple is
def _apple(name, raw, done, rough=0.35):
    m = mat(name, raw, rough, **{'Subsurface Weight': 0.35, 'Subsurface Scale': 0.004, 'Coat Roughness': 0.16}); n, l = m.node_tree.nodes, m.node_tree.links; b = n['Principled BSDF']
    v = n.new('ShaderNodeValue'); COOKS.append(v.outputs[0]); oi = n.new('ShaderNodeObjectInfo'); tx = texture(m, 'ShaderNodeTexNoise', 130); tx.inputs['Detail'].default_value = 5
    def M(op, a, c):
        x = n.new('ShaderNodeMath'); x.operation = op
        for i, q in enumerate((a, c)):
            if isinstance(q, (int, float)): x.inputs[i].default_value = q
            else: l.new(q, x.inputs[i])
        return x.outputs[0]
    a = M('ADD', M('MULTIPLY', tx.outputs[0], 0.9), M('MULTIPLY', oi.outputs['Random'], 0.35)); r1 = ramp_by(m, a, [(0.35, raw[0]), (0.85, raw[1])] if isinstance(raw[0], tuple) else [(0, raw), (1, raw)], None); r2 = ramp_by(m, a, [(0.32, done[0]), (0.60, done[1]), (0.88, done[2])], None)
    mx = n.new('ShaderNodeMixRGB'); l.new(v.outputs[0], mx.inputs[0]); l.new(r1.outputs[0], mx.inputs[1]); l.new(r2.outputs[0], mx.inputs[2]); fl, mr, m3 = texture(m, 'ShaderNodeTexNoise', 900), n.new('ShaderNodeMapRange'), n.new('ShaderNodeMixRGB'); mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value, mr.inputs['To Max'].default_value = 0.57, 0.64, 0.8; l.new(fl.outputs[0], mr.inputs['Value']); l.new(M('MULTIPLY', mr.outputs[0], v.outputs[0]), m3.inputs[0]); l.new(mx.outputs[0], m3.inputs[1]); m3.inputs[2].default_value = (0.13, 0.034, 0.008, 1)       # cinnamon
    l.new(m3.outputs[0], b.inputs['Base Color']); l.new(M('MULTIPLY', v.outputs[0], 0.45), b.inputs['Coat Weight']); return m
def _mk(name, raw, done):
    m0 = mat
    def safe(nm, c, r=0.5, **k): return m0(nm, c[0] if isinstance(c[0], tuple) else c, r, **k)
    globals()['mat'] = safe
    try: return _apple(name, raw, done)
    finally: globals()['mat'] = m0
flesh = _mk('apple flesh', ((0.86, 0.76, 0.47), (0.80, 0.66, 0.34)), ((0.70, 0.40, 0.115), (0.55, 0.255, 0.055), (0.33, 0.115, 0.022)))
skin_cut = _mk('apple skin, cut', ((0.42, 0.026, 0.022), (0.55, 0.16, 0.050)), ((0.40, 0.030, 0.018), (0.34, 0.040, 0.018), (0.22, 0.030, 0.012)))
def cook(k, slump=None):
    """How cooked the apple looks, 0 to 1. slump sets the shape on its own: close to the camera the pieces keep their cut edges."""
    for o in COOKS: o.default_value = k
    for me, raw, done in BEV: me.vertices.foreach_set('co', (raw * (1 - (k if slump is None else slump)) + done * (k if slump is None else slump)).astype('f4').ravel()); me.update()
bumpy(flesh, 'ShaderNodeTexNoise', 420, 0.35, 0.0006)
syrup = mat('syrup', (0.62, 0.30, 0.060), 0.08, **{'Transmission Weight': 0.80, 'IOR': 1.46, 'Coat Weight': 0.6, 'Coat Roughness': 0.03})


def die(s, k):
    """One piece of apple. Raw it is a knife-cut block; cooked it slumps, rounds off and wrinkles. Most pieces keep their skin."""
    r = np.random.RandomState(k); ax = np.array([r.uniform(0.60, 0.85), r.uniform(0.85, 1.15), r.uniform(0.95, 1.35)])[r.permutation(3)]; n = 9; g = np.linspace(-1, 1, n); ids, P, F_, S_ = {}, [], [], []
    for d in range(3):
        for sg in (-1, 1):
            def vid(a, b):
                q = [0, 0, 0]; q[d], q[(d + 1) % 3], q[(d + 2) % 3] = sg, a, b; key = tuple(round(v, 4) for v in q)
                if key not in ids: ids[key] = len(P); P.append(q)
                return ids[key]
            for a in range(n - 1):
                for b in range(n - 1): f = [vid(g[a], g[b]), vid(g[a + 1], g[b]), vid(g[a + 1], g[b + 1]), vid(g[a], g[b + 1])]; F_.append(f if sg > 0 else f[::-1]); S_.append(d * 2 + (sg > 0))
    P = np.array(P, float); thin = int(np.argmax(ax)) if k % 2 else int(np.argsort(ax)[1]); side = thin * 2 + int(r.randint(2))                                                # skin sits on a narrow side, as it does on a real dice
    def shape(e, wob, sag):
        q = P / np.maximum((np.abs(P) ** e).sum(1) ** (1 / e), 1e-6)[:, None]; w = 1 + wob * waves2(q[:, 0] * 1.0 + 0.7 * q[:, 2], q[:, 1] - 0.4 * q[:, 2], 1.5, k) + wob * 0.45 * waves2(q[:, 0] + q[:, 2], q[:, 1] * 1.1 + q[:, 2], 0.6, k + 900); return q * w[:, None] * ax * s / 2 * sag
    raw, done = shape(11, 0.02, 1.0), shape(3.6, 0.085, 1.10); me = bpy.data.meshes.new('die'); me.from_pydata(raw.tolist(), [], F_); me.materials.append(flesh); me.materials.append(skin_cut)
    me.polygons.foreach_set('use_smooth', np.ones(len(F_), bool)); me.polygons.foreach_set('material_index', np.array([1 if (c == side and r is not None and k % 10 < 6) else 0 for c in S_], 'i4')); me.update(); o = bpy.data.objects.new('die', me); scene.collection.objects.link(o)
    o.modifiers.new('s', 'SUBSURF').render_levels = 1; BEV.append((me, raw, done)); return o


def heap(key, n, s, place, statics, frames=150):
    """Dice that have fallen where they lie. Positions are cached."""
    pc = os.path.join(CACHE, key + '.json'); ds = [die(s, k + 7) for k in range(n)]
    if not os.path.exists(pc):
        bpy.ops.rigidbody.world_add(); w = scene.rigidbody_world; w.point_cache.frame_end = frames; w.substeps_per_frame = 20; w.solver_iterations = 30
        def body(o, kind, shape):
            bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(); b = o.rigid_body; b.type, b.collision_shape, b.use_margin, b.collision_margin, b.friction = kind, shape, True, 0.0002, 0.9; return b
        st = statics(); [body(o, 'PASSIVE', 'MESH') for o in st]
        for k, o in enumerate(ds): o.location = place(k); o.rotation_euler = [random.uniform(0, 6.28) for _ in range(3)]; b = body(o, 'ACTIVE', 'CONVEX_HULL'); b.mass, b.linear_damping, b.angular_damping = 0.01, 0.3, 0.6
        for f in range(1, frames + 1): scene.frame_set(f)
        dg = bpy.context.evaluated_depsgraph_get(); ms = [[list(r) for r in o.evaluated_get(dg).matrix_world] for o in ds]; bpy.ops.rigidbody.world_remove(); scene.frame_set(1)
        for o in st: bpy.data.objects.remove(o)
        json.dump(ms, open(pc, 'w'))
    for o, m in zip(ds, json.load(open(pc))): o.matrix_world = Matrix(m)
    bpy.context.view_layer.update(); return ds


def apple_dip(standing=True):
    """What is in the small bowl, around its own origin: (yogurt first, then everything that goes on top)."""
    parts = yogurt_dip((0, 0, 0)); yo, ho, one, dust = parts[0], parts[1], parts[2], [o for o in parts[3:] if math.hypot(*o.location.xy) < 0.030]; [bpy.data.objects.remove(o) for o in parts[3:] if math.hypot(*o.location.xy) >= 0.030]; bpy.data.objects.remove(ho)
    def st(): return [lathe('dome', [(0, 0.0385), (0.030, 0.0375), (0.047, 0.0365)], ceramic, None, 48), lathe('ring', [(0.0315, 0.030), (0.0325, 0.046), (0.040, 0.2)], ceramic, None, 48)]
    ds = heap('dip_apple4', 34, 0.0122, lambda k: (0.018 * math.cos(k * 2.4) * (k % 5) / 4, 0.018 * math.sin(k * 2.4) * (k % 5) / 4, 0.055 + 0.009 * k), st)
    top = [o for o in ds if math.hypot(*o.location.xy) < 0.044 and o.location.z > 0.03]; [setattr(o, 'hide_render', True) for o in ds if o not in top]
    rr = np.random.RandomState(3); ph = rr.uniform(0, 6.28, 5)
    pool = lathe('syrup', [(0, 0.0408), (0.022, 0.0406), (0.0315, 0.0402), (0.0340, 0.0392), (0.0348, 0.0372)], syrup, None, 160, shape=lambda p, a: Vector((p.x, p.y, 0)) * (1 + sum(0.035 * math.sin((i + 2) * a + ph[i]) for i in range(5))) + Vector((0, 0, p.z)))
    for o in top + [pool]: mw = o.matrix_world.copy(); mw.translation.x *= 0.84; mw.translation.y = mw.translation.y * 0.84 + 0.004; o.matrix_world = mw
    pool.scale = (0.88, 0.88, 1); bpy.context.view_layer.update()
    one.location += Vector((0.006, 0.006, 0.004)); one.hide_render = not standing
    return yo, top + [pool] + dust, one
