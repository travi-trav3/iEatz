# P1 The sauce shelf. "You own nine sauces and no dinner."
# Structure: one raking dolly along nine jars, focus landing on each in turn, then past the last jar to
# the real food. The door shuts once and the answer is a print on the outside of it.
from bkit import *

FPS = 24
STEP = 13                                   # frames between jars: a quarter note at about 111 bpm
JAR = [8 + STEP * i for i in range(9)]      # frame each jar comes into focus
FOOD = JAR[-1] + STEP + 4                   # the missing tenth note
BACK, SHUT = 186, 202                       # step back, door lands
PITCH = 0.078
FDIR = '/System/Library/Fonts/Supplemental/'

# ---- the fridge ----
wall = smudged(mottled(bumpy(mat('liner', (0.8, 0.82, 0.82), 0.38), 'ShaderNodeTexNoise', 420, 0.06, 0.0006), (0.735, 0.745, 0.735), (0.81, 0.825, 0.82), 5), 0.26, 0.52, 14)
steel = smudged(mat('rail steel', (0.72, 0.73, 0.74), 0.22, **{'Metallic': 1.0}), 0.16, 0.34, 30)
enamel = smudged(bumpy(mat('door enamel', (0.20, 0.30, 0.25), 0.3, **{'Coat Weight': 0.4, 'Coat Roughness': 0.18}), 'ShaderNodeTexNoise', 90, 0.03, 0.001), 0.28, 0.42, 6)
gasket = mat('gasket', (0.55, 0.56, 0.55), 0.7)
X0, X1, YB, YF = -0.50, 1.22, 0.30, -0.10
box('back', (1.9, 0.02, 2.2), (0.36, YB + 0.01, 0.0), wall, 0)
box('left', (0.05, 0.52, 2.2), (X0 - 0.025, 0.06, 0), wall, 0.01)
box('right', (0.05, 0.52, 2.2), (X1 + 0.025, 0.06, 0), wall, 0.01)
box('shelf', (X1 - X0, 0.40, 0.010), (0.36, 0.10, -0.005), glass, 0.002)
box('shelf front', (X1 - X0, 0.016, 0.026), (0.36, YF - 0.002, -0.006), wall, 0.005)
rail = box('rail', (X1 - X0, 0.006, 0.006), (0.36, YF + 0.008, 0.040), steel, 0.0029)
for k in range(8):
    box('post', (0.005, 0.005, 0.040), (X0 + 0.02 + k * 0.243, YF + 0.008, 0.020), steel, 0.0015)
for z in (0.52, -0.42):
    box('other shelf', (X1 - X0, 0.36, 0.010), (0.36, 0.12, z), glass, 0.002)
    box('other rim', (X1 - X0, 0.016, 0.026), (0.36, YF + 0.03, z), wall, 0.005)
box('drawer', (X1 - X0, 0.35, 0.22), (0.36, 0.12, -0.31), wall, 0.012)
box('drawer pull', (0.6, 0.02, 0.014), (0.36, -0.07, -0.23), wall, 0.005)
box('cabinet left', (0.9, 0.7, 2.6), (X0 - 0.52, 0.25, 0), mat('cabinet', (0.30, 0.25, 0.19), 0.55), 0.004)

# ---- nine sauces ----
gold = lid
smudged(jar_glass, 0.0, 0.13, 34)                                     # handled glass, not showroom glass
white_lid = mat('white lid', (0.85, 0.85, 0.82), 0.35)
black_lid = mat('black lid', (0.02, 0.02, 0.022), 0.3)
red_cap = mat('red cap', (0.45, 0.02, 0.015), 0.32)
green_cap = mat('green cap', (0.03, 0.20, 0.07), 0.35)
blue_lid = mat('blue lid', (0.03, 0.12, 0.34), 0.3)


def sauce_mat(name, a, b, scale=30, bump=0.0, rough=0.28):
    m = mottled(mat(name, a, rough, **{'Coat Weight': 0.5, 'Coat Roughness': 0.05, 'Subsurface Weight': 0.15, 'Subsurface Scale': 0.004}), a, b, scale)
    return bumpy(m, 'ShaderNodeTexNoise', 120, bump, 0.002) if bump else m


def label_mat(name, c):
    return bumpy(mat('label ' + name, c, 0.6), 'ShaderNodeTexNoise', 500, 0.10, 0.0004)


def vessel(i, name, R, H, neck, neck_h, fill, content, cap, cap_h, words, lab, txt, font, size, z0, z1, yaw=0, cap_r=None, stripe=None):
    """A glass jar or bottle: body radius R, height H to the shoulder, neck radius, contents to `fill`."""
    g = group((i * PITCH, 0.012 * math.sin(i * 2.3), 0), (0, 0, math.radians(-45 + yaw)))
    t = 0.0022
    sh = max(0.010, (R - neck) * 0.95)                              # height of the shoulder
    outer = [(0, 0), (R - 0.005, 0), (R - 0.0015, 0.0015), (R, 0.006), (R, H)]
    for k in range(1, 9):
        a = k / 8 * math.pi / 2
        outer.append((neck + (R - neck) * math.cos(a) ** 1.1, H + sh * math.sin(a)))
    top = H + sh + neck_h
    outer.append((neck, top))
    inner = [(max(0, r - t), max(0.004, z - (0 if z > 0.01 else 0))) for r, z in reversed(outer[1:])]
    prof = outer + [(neck - t, top)] + inner[1:] + [(0, 0.004)]
    lathe('glass ' + name, prof, jar_glass, g, 96, sharp=60)
    zf = fill * H                                                    # contents sit just inside the glass wall
    body = [(0, 0.0042), (R - t - 0.004, 0.0042), (R - t - 0.0004, 0.0085)]
    if zf <= H:
        body += [(R - t - 0.0004, zf), (R - t - 0.0012, zf + 0.0012), (R * 0.5, zf - 0.001), (0, zf - 0.002)]
    else:
        body += [(R - t - 0.0004, H)] + [(max(0.002, r - t - 0.0004), z) for r, z in outer[5:] if z < zf]
        body.append((0, body[-1][1]))
    lathe('contents ' + name, body, content, g, 72, lambda p, a: p + Vector((0, 0, 0.0016 * noise.noise(Vector((p.x * 60, p.y * 60, i * 7))) if p.z > zf - 0.004 else 0)), 50)
    cr = cap_r or neck + 0.003
    lathe('cap ' + name, [(0, top + 0.003), (cr - 0.003, top + 0.003), (cr - 0.0006, top + 0.002), (cr, top - 0.001), (cr, top - cap_h), (cr - 0.0015, top - cap_h - 0.0006), (neck + 0.0004, top - cap_h)], cap, g, 144,
          lambda p, a: Vector((p.x * (1 + 0.010 * math.cos(48 * a)), p.y * (1 + 0.010 * math.cos(48 * a)), p.z)) if top - cap_h <= p.z <= top - 0.0009 and math.hypot(p.x, p.y) > cr - 0.0004 else p)
    lm = label_mat(name, lab)
    wrap_label(g, R, z0, z1, lm, 1.25)
    ink_m = mat('ink ' + name, txt, 0.6)
    if stripe:
        sm = mat('stripe ' + name, stripe, 0.6)
        wrap_label(g, R, z0 + 0.002, z0 + 0.0055, sm, 1.25, 0.0006); wrap_label(g, R, z1 - 0.0055, z1 - 0.002, sm, 1.25, 0.0006)
    mid, n = (z0 + z1) / 2, len(words)
    for k, w in enumerate(words):
        text(w, size, ink_m, g, (0, 0, mid + ((n - 1) / 2 - k) * size * 0.98), FDIR + font, R + 0.0006)
    return g


CREAM, WHITE = (0.84, 0.78, 0.62), (0.86, 0.86, 0.83)
mustard = sauce_mat('mustard', (0.72, 0.42, 0.015), (0.62, 0.33, 0.012), 60, 0.15)
hot = sauce_mat('hot sauce', (0.62, 0.05, 0.008), (0.50, 0.03, 0.006), 30)
bbq = sauce_mat('bbq', (0.10, 0.022, 0.008), (0.06, 0.013, 0.006), 30)
crisp = sauce_mat('chili crisp', (0.30, 0.025, 0.006), (0.55, 0.14, 0.02), 170, 0.9)
soy = sauce_mat('soy', (0.018, 0.007, 0.004), (0.028, 0.010, 0.005), 10, 0, 0.08)
mayo = sauce_mat('mayo', (0.86, 0.80, 0.64), (0.82, 0.75, 0.58), 25, 0.2, 0.35)
ketchup = sauce_mat('ketchup', (0.52, 0.018, 0.008), (0.44, 0.013, 0.006), 20)
ranch = sauce_mat('ranch', (0.90, 0.88, 0.80), (0.74, 0.76, 0.62), 230, 0, 0.35)
for m_, c_ in ((mayo, (0.86, 0.78, 0.60)), (ranch, (0.84, 0.82, 0.72)), (mustard, (0.70, 0.40, 0.02))):   # two walls of glass eat the light; give the pale ones a little back
    b_ = m_.node_tree.nodes['Principled BSDF']; b_.inputs['Emission Color'].default_value, b_.inputs['Emission Strength'].default_value = (*c_, 1), 0.22
salsa = sauce_mat('salsa', (0.58, 0.045, 0.012), (0.30, 0.12, 0.02), 95, 0.8)

vessel(0, 'mustard', 0.036, 0.082, 0.031, 0.012, 0.93, mustard, gold, 0.013, ['mustard'], CREAM, (0.28, 0.10, 0.01), 'Georgia Bold.ttf', 0.0128, 0.020, 0.064, 4, stripe=(0.55, 0.28, 0.01))
vessel(1, 'hot', 0.025, 0.112, 0.0105, 0.034, 1.10, hot, green_cap, 0.022, ['hot', 'sauce'], WHITE, (0.50, 0.02, 0.01), 'Impact.ttf', 0.0190, 0.022, 0.086, -5)
vessel(2, 'bbq', 0.031, 0.110, 0.0145, 0.026, 0.92, bbq, black_lid, 0.020, ['smoky', 'BBQ'], (0.11, 0.05, 0.025), (0.86, 0.66, 0.34), 'Rockwell.ttc', 0.0160, 0.024, 0.084, 3, stripe=(0.70, 0.45, 0.16))
vessel(3, 'crisp', 0.034, 0.070, 0.030, 0.010, 0.95, crisp, black_lid, 0.013, ['chili', 'crisp'], (0.55, 0.03, 0.015), (0.90, 0.74, 0.36), 'Arial Black.ttf', 0.0128, 0.016, 0.056, -4)
vessel(4, 'soy', 0.027, 0.100, 0.0115, 0.030, 0.97, soy, red_cap, 0.020, ['soy', 'sauce'], CREAM, (0.06, 0.02, 0.01), 'Georgia Bold.ttf', 0.0150, 0.022, 0.074, 5, stripe=(0.45, 0.02, 0.015))
vessel(5, 'mayo', 0.037, 0.088, 0.032, 0.012, 0.90, mayo, blue_lid, 0.014, ['mayo'], (0.05, 0.16, 0.40), WHITE, 'Arial Rounded Bold.ttf', 0.0190, 0.024, 0.066, -3)
vessel(6, 'ketchup', 0.030, 0.116, 0.0125, 0.034, 0.90, ketchup, white_lid, 0.022, ['ketchup'], WHITE, (0.50, 0.015, 0.01), 'Arial Black.ttf', 0.0098, 0.030, 0.084, 2, stripe=(0.50, 0.015, 0.01))
vessel(7, 'ranch', 0.032, 0.104, 0.0165, 0.022, 0.95, ranch, green_cap, 0.018, ['ranch', 'dressing'], (0.06, 0.24, 0.10), WHITE, 'Trebuchet MS Bold.ttf', 0.0118, 0.024, 0.078, -4)
vessel(8, 'salsa', 0.037, 0.078, 0.032, 0.012, 0.94, salsa, gold, 0.013, ['salsa'], (0.88, 0.62, 0.10), (0.42, 0.02, 0.01), 'Impact.ttf', 0.0235, 0.018, 0.060, 3)

# ---- the real food, past the end of the row ----
tort = bumpy(mottled(mat('tortilla', (0.78, 0.62, 0.40), 0.7), (0.80, 0.66, 0.45), (0.50, 0.30, 0.13), 48), 'ShaderNodeTexNoise', 90, 0.3, 0.001)
film = lets_light_through(smudged(mat('film', (1, 1, 1), 0.08, **{'Transmission Weight': 1.0, 'IOR': 1.12}), 0.03, 0.2, 40), (0.97, 0.97, 0.97))
cheddar = bumpy(mottled(mat('cheddar', (0.85, 0.40, 0.04), 0.35, **{'Subsurface Weight': 0.3, 'Subsurface Scale': 0.006, 'Coat Weight': 0.6, 'Coat Roughness': 0.12}), (0.80, 0.36, 0.035), (0.86, 0.43, 0.06), 30), 'ShaderNodeTexNoise', 35, 0.25, 0.003)
FACE = math.radians(-52)                                             # everything here is turned to the camera


def spot(right, deep, z=0.0):
    """A place in the food group, measured across and into the picture."""
    c = Vector((0.935, 0.085, z)); r = Vector((math.cos(FACE), math.sin(FACE), 0)); d = Vector((-math.sin(FACE), math.cos(FACE), 0))
    return c + r * right + d * deep


egg_carton(spot(-0.030, 0.050), FACE + 0.06, 'eggs, one dozen')
# tortillas: a stack in a clear bag, leaning on the wall behind the eggs
g = group(spot(0.055, 0.128, 0.086), (math.radians(-14), 0, FACE))
stack = group((0, 0, 0), (math.radians(90), 0, 0)); stack.parent = g
for k in range(8):
    ph = k * 3.1
    lathe('tortilla', [(0, 0.0011), (0.076, 0.0011), (0.0785, 0), (0.076, -0.0011), (0, -0.0011)], tort, stack, 72,
          lambda p, a: p * (1 + 0.012 * math.sin(3 * a + ph)) + Vector((0, 0, 0.0012 * math.sin(4 * a + ph) * (p.length / 0.078) ** 2)), 60).location = (random.uniform(-0.0015, 0.0015), random.uniform(-0.0015, 0.0015), k * 0.0026)
lb = box('tortilla label', (0.118, 0.0008, 0.034), (0, -0.0225, 0.032), label_mat('tort', (0.62, 0.10, 0.04)), 0); lb.parent = g
text('tortillas', 0.0225, mat('ink tort', (0.92, 0.84, 0.66), 0.6), g, (0, -0.0231, 0.032), ROUNDED)
# cheddar block
g = group(spot(-0.055, -0.070), (0, 0, FACE - 0.18))
box('cheddar', (0.108, 0.046, 0.050), (0, 0, 0.0255), cheddar, 0.004).parent = g
box('cheddar label', (0.076, 0.0470, 0.0508), (0, 0, 0.0255), label_mat('ched', (0.86, 0.82, 0.70)), 0.0035).parent = g
text('cheddar', 0.0170, mat('ink ched', (0.42, 0.10, 0.005), 0.6), g, (0, -0.0238, 0.0255), ROUNDED)
# spinach in a clear box on top of the eggs
g = group(spot(-0.075, 0.050, 0.0775), (0, 0, FACE - 0.05))
BW, BD, BH = 0.158, 0.098, 0.074
for nm, s, l in [('f', (BW, 0.0010, BH), (0, -BD / 2, BH / 2)), ('b', (BW, 0.0008, BH), (0, BD / 2, BH / 2)), ('l', (0.0008, BD, BH), (-BW / 2, 0, BH / 2)), ('r', (0.0008, BD, BH), (BW / 2, 0, BH / 2)), ('t', (BW + 0.006, BD + 0.006, 0.0009), (0, 0, BH))]:
    box('tub ' + nm, s, l, film, 0).parent = g
box('tub rim', (BW + 0.008, BD + 0.008, 0.004), (0, 0, BH - 0.004), film, 0.001).parent = g
leaf_m, stalk_m = leaf_material(), mat('leaf stalk', (0.20, 0.33, 0.08), 0.4)
leaves = [leaf_mesh(k, leaf_m, stalk_m) for k in range(12)]
for k in range(210):
    me = leaves[k % 12]
    for attempt in range(400):                                       # packed to the walls, nothing through them
        sc = random.uniform(0.55, 0.72)
        m_ = Matrix.LocRotScale(Vector((random.uniform(-0.070, 0.070), random.uniform(-0.041, 0.041), random.uniform(0.006, 0.060))),
                                Matrix.Rotation(random.uniform(0, 6.3), 3, 'Z').to_quaternion() @ Quaternion((1, 0, 0), random.gauss(0, 0.7)) @ Quaternion((0, 1, 0), random.gauss(0, 0.7)), Vector((sc,) * 3))
        if all(abs(c.x) < BW / 2 - 0.002 and abs(c.y) < BD / 2 - 0.002 and 0.002 < c.z < BH - 0.004 for c in (m_ @ v.co for v in me.vertices)):
            break
    else:
        continue
    lf = bpy.data.objects.new('leaf', me); scene.collection.objects.link(lf); lf.parent = g; lf.matrix_local = m_
box('tub label', (0.098, 0.0008, 0.026), (0, -BD / 2 - 0.0008, 0.030), label_mat('spin', (0.06, 0.26, 0.09)), 0).parent = g
text('spinach', 0.0195, mat('ink spin', WHITE, 0.6), g, (0, -BD / 2 - 0.0014, 0.030), ROUNDED)
TOMS = [(0.037, -0.060, 0.034, 0.3), (0.112, 0.008, 0.036, 1.7), (0.108, -0.066, 0.033, 2.6)]
assert all(math.dist(a[:2], b[:2]) > a[2] + b[2] for a in TOMS for b in TOMS if a is not b), 'tomatoes overlap'
for r, d, R, ph in TOMS:
    p = spot(r, d); assert p.y - R > YF + 0.016, f'tomato touches the rail: {p.y - R:.3f}'
    tomato_at(p.x, p.y, 0, R, (0.35 + ph * 0.06, -0.25 + 0.2 * ph, ph), ph, 26)

# other shelves, only ever seen in the step back
g = group((0.05, 0.10, 0.525)); lathe('tub', [(0, 0), (0.05, 0), (0.058, 0.10), (0.06, 0.102), (0.06, 0.112), (0, 0.112)], tub, g, 64)
g = group((0.62, 0.12, 0.525)); box('butter', (0.13, 0.07, 0.045), (0, 0, 0.0225), carton, 0.004).parent = g

# ---- the door: hinged on the right, open at the start ----
HX, HY = X1 + 0.05, YF - 0.035
DW = X1 - X0 + 0.10
hinge = group((HX, HY, 0))
door = box('door', (DW, 0.055, 2.2), (-DW / 2, -0.0275, 0), enamel, 0.012); door.parent = hinge
box('door seal', (DW - 0.04, 0.012, 2.1), (-DW / 2, 0.006, 0), gasket, 0.004).parent = hinge
PX = 0.40                                                            # where the print hangs
face = group((PX - HX, -0.0556, 0)); face.parent = hinge
curl = lambda a: (lambda u, v: 0.0008 + a * (max(0, abs(u - 0.5) * 2 - 0.35) ** 2 + 0.7 * max(0, 0.45 - v) ** 2))
pr = sheet('print', 0.250, 0.2396, picture('p1 print', 'p1-print.png', 0.42, 0.25), face, curl(0.010)); pr.location = (-0.004, 0, 0.082); pr.rotation_euler = (0, math.radians(-1.6), 0)
cd = sheet('card', 0.190, 0.1351, picture('p1 card', 'p1-card.png', 0.5), face, curl(0.006)); cd.location = (0.020, 0, -0.128); cd.rotation_euler = (0, math.radians(2.2), 0)
mag = lambda c: mat('magnet', c, 0.25, **{'Coat Weight': 0.6})
for loc, c, R in [((-0.002, -0.001, 0.192), (0.62, 0.05, 0.02), 0.0125), ((0.092, -0.001, -0.076), (0.86, 0.60, 0.08), 0.0110)]:
    m_ = lathe('magnet', [(0, 0.008), (R - 0.003, 0.008), (R - 0.0008, 0.0072), (R, 0.005), (R, 0), (0, 0)], mag(c), face, 64)
    m_.location, m_.rotation_euler = loc, (math.pi / 2, 0, 0)

# ---- light: the fridge's own lamp, and a dim warm kitchen behind us ----
LAMP, FRONT = 6.0, 1.6
lamp = area((0.36, -0.02, 0.50), (0.36, 0.05, 0), LAMP, 1.3, (1.0, 0.955, 0.89), 0.10)
front = area((0.30, -0.13, 0.50), (0.36, 0.10, 0.0), FRONT, 1.4, (0.95, 0.97, 1.0), 0.05)
kitchen = area((-0.9, -2.0, 1.5), (0.4, -0.1, 0.0), 78, 0.7, (1.0, 0.76, 0.50))
fill = area((1.9, -2.4, 0.6), (0.4, -0.1, 0.0), 12, 1.4, (0.72, 0.82, 1.0))
bg = world((0.020, 0.018, 0.016), 1.0)

scene.view_settings.look = 'AgX - High Contrast'
cam = camera(25, 1.0)
OFF = Vector((-0.325, -0.325))


def cam_x(f):
    end = 8 * PITCH
    v = PITCH / STEP
    if f <= JAR[-1]:
        return (f - JAR[0]) * v
    k = min(1.0, (f - JAR[-1]) / 26)                                 # coast to a stop on the food
    return end + v * 26 * (k - k * k / 2)


def focus_point(f):
    pts = [Vector((i * PITCH, -0.02, 0.05)) for i in range(9)] + [Vector((*spot(0, -0.03)[:2], 0.06))]
    at = JAR + [FOOD]
    p = pts[0]
    for i in range(1, 10):
        span = 6 if i < 9 else 13                                    # the last pull is slower
        p = p.lerp(pts[i], smooth((f - (at[i] - span)) / span)) if f > at[i] - span else p
    return p


def place(f):
    x = cam_x(f)
    wide, late = smooth(1 - f / 40), smooth((f - JAR[-1]) / 28)       # opens on the whole row, settles on the food
    p0 = Vector((x + OFF.x, OFF.y, 0.180 + 0.012 * wide)); a0 = Vector((x + 0.225 + 0.062 * wide - 0.035 * late, 0.028, 0.078))
    p1 = Vector((PX, -1.62, -0.018)); a1 = Vector((PX, 0, -0.018))
    b = smooth((f - BACK) / (SHUT - BACK - 2))
    cam.location = p0.lerp(p1, b)
    look(cam, a0.lerp(a1, b))
    cam.data.lens = 25 + (58 - 25) * b
    fp = focus_point(f)
    d0 = (fp - cam.location).length
    cam.data.dof.focus_distance = d0 + (1.42 - d0) * b if b else d0
    cam.data.dof.aperture_fstop = 1.0 + 1.6 * smooth(1 - f / 6) + 3 * b
    # the door comes round behind the step back and lands on the beat, with a tiny rebound
    k = min(1, max(0, (f - (BACK + 2)) / (SHUT - BACK - 2)))
    ang = 98 * (1 - k ** 1.9)
    if f > SHUT:
        ang = 0.8 * math.exp(-(f - SHUT) / 2.2) * abs(math.sin((f - SHUT) * 1.1))
    hinge.rotation_euler = (0, 0, math.radians(ang))



# keyed so the step back and the door have real motion blur
for f in range(0, 262):
    place(f)
    for o, paths in ((cam, ('location', 'rotation_euler')), (cam.data, ('lens', 'dof.focus_distance', 'dof.aperture_fstop')), (hinge, ('rotation_euler',))):
        for path in paths:
            o.keyframe_insert(path, frame=f)
scene.render.motion_blur_shutter = 0.5


def pose(f):
    scene.frame_set(f)
    scene.render.use_motion_blur = BACK <= f <= SHUT
    inside = f < SHUT
    lamp.data.energy, front.data.energy = LAMP * inside, FRONT * inside
    scene.view_settings.exposure = -0.42 + 1.12 * smooth((f - SHUT + 4) / 10)    # the eye opens up once the lamp goes


run(pose)
