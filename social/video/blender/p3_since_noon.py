# P3 Since noon. "The groceries have been here since noon."
# Structure: one locked-off shot as a time-lapse. Nothing on the counter moves, the sun does. In the dark an
# under-cabinet light clicks on and lands on the receipt, and the dinner is a print standing in that light.
from bkit import *

SUNSET, DARK, CLICK, PRINT = 132, 146, 172, 224          # sun gone, night settled, light on, print lands

# ---- the kitchen ----
def grained(name, a, b, stretch, rough):
    """Wood: noise pulled long along x, with finer streaks inside it."""
    m = mat(name, a, rough, **{'Coat Weight': 0.15, 'Coat Roughness': 0.3}); n, l = m.node_tree.nodes, m.node_tree.links
    mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch
    l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector'])
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value, t.inputs['Detail'].default_value, t.inputs['Distortion'].default_value = 6, 9, 0.6
    l.new(mp.outputs[0], t.inputs['Vector'])
    r = n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = 0.34, 0.66
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*a, 1), (*b, 1)
    l.new(t.outputs[0], r.inputs['Fac']); l.new(r.outputs[0], n['Principled BSDF'].inputs['Base Color'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = 0.18, 0.0008
    l.new(t.outputs[0], bp.inputs['Height']); l.new(bp.outputs[0], n['Principled BSDF'].inputs['Normal'])
    return m


paint = bumpy(mat('cabinet paint', (0.055, 0.10, 0.085), 0.42), 'ShaderNodeTexNoise', 60, 0.04, 0.001)
grout = mat('grout', (0.56, 0.53, 0.47), 0.9)
for k in range(9):                                        # a worktop of glued oak staves
    w = grained(f'oak{k}', *random.choice([((0.30, 0.165, 0.075), (0.47, 0.29, 0.145)), ((0.34, 0.19, 0.09), (0.52, 0.33, 0.17)), ((0.27, 0.145, 0.065), (0.43, 0.26, 0.13))]), (1.1, 11 + k, 11), 0.40)
    box('stave', (2.6, 0.0715, 0.040), (random.uniform(-0.2, 0.2), 0.036 + k * 0.072, -0.020), w, 0.0012)
box('wall', (2.8, 0.02, 1.8), (0, 0.6545, 0.6), grout, 0)
glaze = [smudged(bumpy(mat(f'tile{k}', c, 0.12, **{'Coat Weight': 0.6, 'Coat Roughness': 0.05}), 'ShaderNodeTexNoise', 26, 0.22, 0.003), 0.08, 0.26, 20)
         for k, c in enumerate([(0.74, 0.70, 0.61), (0.70, 0.66, 0.57), (0.77, 0.735, 0.65), (0.72, 0.665, 0.56)])]
for j in range(12):
    for i in range(-10, 11):
        t = box('tile', (0.1265, 0.010, 0.0605), (i * 0.13 + (0.065 if j % 2 else 0), 0.647 + random.uniform(-0.0008, 0.0008), 0.032 + j * 0.064), random.choice(glaze), 0.0016)
        t.rotation_euler = (random.gauss(0, 0.006), 0, random.gauss(0, 0.0035))
        c_ = Vector((i * 0.13 + (0.065 if j % 2 else 0), 0.647, 0.032 + j * 0.064))
        if t.location.length < 1e-6:                      # turn about its own middle, or it sinks into the grout
            t.location = c_ - t.rotation_euler.to_matrix() @ c_
box('upper cabinet', (2.6, 0.60, 0.6), (0, 0.36, 0.925), paint, 0.004)
box('light rail', (2.6, 0.018, 0.035), (0, 0.068, 0.610), paint, 0.002)
box('fixture', (0.50, 0.030, 0.012), (0.02, 0.115, 0.619), mat('fixture', (0.6, 0.6, 0.58), 0.4), 0.003)
box('toe', (2.6, 0.02, 1.0), (0, 0.045, -0.56), paint, 0.004)
for x in (-0.62, -0.005, 0.61):
    box('drawer front', (0.605, 0.02, 0.17), (x, 0.022, -0.150), paint, 0.003)
    box('door front', (0.605, 0.02, 0.6), (x, 0.022, -0.545), paint, 0.003)
    k = lathe('knob', [(0, 0.024), (0.012, 0.0235), (0.0145, 0.019), (0.012, 0.013), (0.006, 0.010), (0.006, 0)], lid, None, 48); k.location, k.rotation_euler = (x, 0.012, -0.150), (math.pi / 2, 0, 0)

# ---- paper bags ----
kraft = bumpy(mottled(mat('kraft', (0.45, 0.29, 0.155), 0.82), (0.40, 0.255, 0.130), (0.49, 0.325, 0.175), 90), 'ShaderNodeTexNoise', 520, 0.22, 0.0005)


def bag(loc, rot, W, D, H, seed):
    g = group(loc, (0, 0, rot)); nu, nv = 200, 84
    sv = Vector((seed * 3.7, seed * 1.3, seed * 2.1)); pts, fs = [], []
    per = 2 * (W + D)
    def outline(s):
        s = s % per
        for ln, a, b in ((W, (-W / 2, -D / 2), (1, 0)), (D, (W / 2, -D / 2), (0, 1)), (W, (W / 2, D / 2), (-1, 0)), (D, (-W / 2, D / 2), (0, -1))):
            if s <= ln:
                return Vector((a[0] + b[0] * s, a[1] + b[1] * s, 0)), Vector((b[1], -b[0], 0)), s / ln
            s -= ln
    ridge = lambda p: 1 - abs(2 * noise.noise(p))
    for j in range(nv + 1):
        v = j / nv
        for i in range(nu):
            p, nrm, e = outline(per * i / nu)
            z = v * H
            q = Vector((p.x, p.y, z)) + sv
            face = math.sin(math.pi * e) ** 0.6                       # creased corners stay put, faces buckle
            am = 0.35 + 0.9 * v
            dsp = face * am * (0.0075 * noise.noise(q * 9) + 0.0055 * (ridge(q * 17) - 0.6) + 0.0026 * (ridge(q * 41) - 0.6))
            side = 1 if abs(nrm.x) > 0.5 else 0
            gusset = -0.016 * side * v * (1 - abs(2 * e - 1)) ** 1.0    # the side folds in along its middle
            slump = 0.012 * v * v * noise.noise(Vector((seed, z * 5, 0)))
            top = 0.0022 * (1 if (i // 1) % 2 else -1) if j == nv else 0  # pinked edge
            top += 0.006 * noise.noise(Vector((p.x * 14, p.y * 14, seed))) * v ** 4
            pts.append(p + nrm * (dsp + gusset) + Vector((slump, slump * 0.5, z + top)))
    for j in range(nv):
        for i in range(nu):
            k = (i + 1) % nu
            fs.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i))
    o = mesh('bag', pts, fs, kraft, g, 34)
    s = o.modifiers.new('thick', 'SOLIDIFY'); s.thickness = 0.0007
    return g


back = bag((-0.125, 0.395, 0.0), math.radians(9), 0.235, 0.135, 0.335, 3)
front = bag((0.118, 0.300, 0.0), math.radians(-7), 0.225, 0.130, 0.300, 8)
# what the receipt says is in them: bread, olive oil
crust = bumpy(mottled(mat('crust', (0.5, 0.26, 0.09), 0.6), (0.36, 0.165, 0.05), (0.62, 0.37, 0.155), 38), 'ShaderNodeTexNoise', 70, 0.5, 0.002)
flourcut = bumpy(mat('cut', (0.74, 0.55, 0.33), 0.8), 'ShaderNodeTexNoise', 90, 0.5, 0.002)
g = group((-0.155, 0.405, 0.200), (math.radians(6), math.radians(-9), 0.5))
lathe('baguette', [(0.034 * min(1, math.sin(math.pi * min(0.5, (1 - k / 60) * 1.9)) ** 0.6) if k < 60 else 0, -0.2 + 0.40 * k / 60) for k in range(61)], crust, g, 64, lambda p, a: Vector((p.x * (1 + 0.05 * noise.noise(p * 24)), p.y * (1 + 0.05 * noise.noise(p * 24)), p.z)), None)
for z in (0.045,):                                          # one near the bag's mouth read as a shard of white
    c = lathe('slash', [(0.010 * math.sin(math.pi * k / 20) if 0 < k < 20 else 0, -0.034 + 0.068 * k / 20) for k in range(21)], flourcut, g, 24, None, None)
    c.location, c.rotation_euler = (-0.006, -0.0240, z), (0, 0.30, 0)
g = group((-0.070, 0.400, 0.110), (0, math.radians(4), 0))
oil = mat('oil', (0.55, 0.50, 0.06), 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.47})
lathe('oil bottle', [(0, 0), (0.030, 0), (0.030, 0.165), (0.026, 0.180), (0.0125, 0.200), (0.0115, 0.250), (0, 0.250)], oil, g, 64, sharp=60)
lathe('oil cap', [(0, 0.262), (0.0135, 0.262), (0.0140, 0.260), (0.0140, 0.232), (0.0118, 0.232)], label_green, g, 64)

# ---- the receipt: out of the front bag, over its edge and down the front ----
RW = 0.100; RL = RW * 1380 / 800
path = []                                                 # (y off the bag front, z) by length, from inside the bag to the curled end
Z0 = 0.302
for k in range(-14, 73):
    s = k / 72 * RL * 1.0
    if k < 0:
        path.append((0.0035 + 0.030 * (-k / 14), Z0 + 0.004 - 0.045 * (k / 14) ** 2, 0.0))
    else:
        u = k / 72
        path.append((-0.0085 - 0.010 * math.sin(u * 3.0) - 0.034 * max(0, u - 0.72) ** 1.6 * 6, Z0 - s * (1 - 0.10 * max(0, u - 0.72) * 3), u))
pts, fs, uvs = [], [], []
NX = 16
for j, (y, z, u) in enumerate(path):
    for i in range(NX + 1):
        a = i / NX - 0.5
        pts.append((a * RW, y - 0.0045 * (1 - (2 * a) ** 2) * (0.4 + u), z)); uvs.append((i / NX, 1 - u if j >= 14 else 0.999))
        if i and j:
            q = j * (NX + 1) + i; fs.append((q - 1, q, q - NX - 1, q - NX - 2))
me = bpy.data.meshes.new('receipt'); me.from_pydata(pts, [], fs)
lay = me.uv_layers.new(name='UVMap')
for lp in me.loops:
    lay.data[lp.index].uv = uvs[lp.vertex_index]
for p in me.polygons:
    p.use_smooth = True
me.materials.append(picture('receipt', 'p3-receipt.png', 0.55))
rc = bpy.data.objects.new('receipt', me); scene.collection.objects.link(rc)
rc.parent = front; rc.location = (0.012, -0.065 - 0.003, 0); rc.rotation_euler = (0, math.radians(1.5), 0)

# ---- the print, stood against the back bag ----
PW = 0.262; PH = PW * 780 / 1200
pg = group((-0.108, 0.128, 0.0), (math.radians(-17), 0, math.radians(3)))
ph = sheet('dinner print', PW, PH, picture('p3 photo', 'p3-photo.png', 0.62), pg, lambda u, v: 0.004 * (2 * u - 1) ** 2, thick=0.0006)
ph.location = (0, 0, PH / 2 + 0.001)
# ---- the sign-off: label tape on the edge of the worktop. It is only there once the light is on ----
tape = sheet('tape', 0.400, 0.0380, picture('tape', 'p3-tape.png', 0.4, 0.2), group((-0.006, -0.0006, -0.0205), (0, math.radians(0.8), 0)), lambda u, v: 0.0003, thick=0.0002)

# ---- light ----
WX = -1.0                                                 # a window in the left-hand wall, out of frame
blind = mat('outside wall', (0.5, 0.5, 0.5), 0.9)
Y0, Y1, Za, Zb = -0.62, 0.52, 0.42, 1.08
for size, loc in (((0.03, 6, 3), (WX, 0, Zb + 1.5)), ((0.03, 6, 2), (WX, 0, Za - 1.0)), ((0.03, 3, 1.2), (WX, Y0 - 1.5, 0.75)), ((0.03, 3, 1.2), (WX, Y1 + 1.5, 0.75)),
                  ((0.03, 0.035, 0.7), (WX, -0.05, 0.75)), ((0.03, 1.2, 0.030), (WX, -0.05, 0.75))):
    box('window wall', size, loc, blind, 0)
sd = bpy.data.lights.new('sun', 'SUN'); sd.angle = math.radians(0.8)
sun = bpy.data.objects.new('sun', sd); scene.collection.objects.link(sun)
sky = area((WX + 0.05, -0.05, 0.85), (0.1, 0.3, 0.1), 1, 1.1, size_y=0.75)
room = area((0.5, -2.3, 1.3), (0, 0.3, 0.1), 1, 2.4)
strip = area((0.02, 0.112, 0.611), (0.02, 0.150, 0.0), 1, 0.48, (1.0, 0.71, 0.42), 0.02)
sp = bpy.data.lights.new('pool', 'SPOT'); sp.spot_size, sp.spot_blend, sp.shadow_soft_size, sp.color = math.radians(74), 0.9, 0.03, (1.0, 0.73, 0.45)
pool = bpy.data.objects.new('pool', sp); scene.collection.objects.link(pool)
pool.location = (0.04, -0.10, 0.600); pool.rotation_euler = (Vector((0.045, 0.20, 0.08)) - pool.location).to_track_quat('-Z', 'Y').to_euler()
bounce = area((0.0, -0.9, 0.35), (0, 0.1, 0.0), 1, 0.9, (1.0, 0.76, 0.52))
bgnode = world((0.02, 0.025, 0.04), 1.0)
scene.view_settings.look = 'AgX - Medium High Contrast'

cam = camera(40)
cam.location = (0.0, -1.34, 0.46)
look(cam, (0.0, 0.24, 0.190))
cam.data.dof.use_dof, cam.data.dof.aperture_fstop = True, 3.2
cam.data.dof.focus_distance = 1.52


def mixc(stops, s):
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if s <= b:
            k = min(1, max(0, (s - a) / (b - a)))
            return tuple(x + (y - x) * k for x, y in zip(ca, cb))
    return stops[-1][1]


def pose(f):
    s = f / SUNSET
    el = math.radians(3 + 43 * (1 - min(1, s)) ** 1.25)               # high at noon, on the horizon at the end
    az = 0.30 + 0.10 * s
    d = Vector((math.cos(el), math.cos(el) * az, -math.sin(el)))
    sun.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cloud = 1 - 0.30 * max(0, noise.noise(Vector((f * 0.11, 3.3, 0)))) - 0.10 * abs(noise.noise(Vector((f * 0.7, 9.1, 0))))
    sd.energy = 7.5 * cloud * min(1, max(0, (1.0 - s) / 0.16)) ** 0.8
    sd.color = mixc([(0, (1, 0.955, 0.88)), (0.45, (1, 0.90, 0.74)), (0.72, (1, 0.66, 0.34)), (1.0, (1, 0.36, 0.12))], s)
    n = f / DARK
    sky.data.color = mixc([(0, (0.86, 0.94, 1)), (0.6, (1, 0.90, 0.78)), (0.82, (1, 0.62, 0.45)), (0.92, (0.45, 0.45, 0.85)), (1.0, (0.22, 0.34, 0.80))], n)
    lv = mixc([(0, (1.0,)), (0.6, (0.72,)), (0.82, (0.36,)), (0.92, (0.20,)), (1.0, (0.13,))], n)[0]
    sky.data.energy = 26 * lv
    room.data.color, room.data.energy = sky.data.color, 46 * lv
    bgnode.inputs['Strength'].default_value = lv
    # the switch: on, a blink, on
    on = 0 if f < CLICK else {0: 0.75, 1: 0.12, 2: 0.55}.get(f - CLICK, 1.0)
    strip.data.energy, sp.energy, bounce.data.energy = 3.2 * on, 7.0 * on, 5.0 * on
    scene.view_settings.exposure = 0.25 + 0.45 * smooth((n - 0.7) / 0.3) if f < CLICK else 0.50
    k = smooth((f - (PRINT - 9)) / 9)
    pg.location = (-0.108 - 0.42 * (1 - k), 0.128, 0.0); pg.rotation_euler = (math.radians(-17 + 9 * (1 - k)), 0, math.radians(3 + 14 * (1 - k)))
    ph.hide_render = f <= PRINT - 9
    tape.hide_render = f < CLICK


run(pose)
