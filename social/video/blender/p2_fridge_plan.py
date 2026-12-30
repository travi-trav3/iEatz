# P2 The plan on the fridge. "Sunday you planned seven dinners. It is Wednesday."
# Structure: one push-in on a fridge door. Seven excuses bury a seven-dinner plan, everything falls at
# once, and the one paper still up is the receipt. The dinners arrive on a new sheet beside it.
# The door is flat, so the push-in is done in the edit: this renders wide (1440) and the camera never moves.
from bkit import *

NOTE_AT = [28, 46, 61, 73, 83, 90, 95]       # seven notes, getting faster and out of time
DROP = 122
SHEET = 206                                  # the new sheet clicks into place
VW = 0.50                                    # width of the view on the door, metres

enamel = smudged(bumpy(mat('door enamel', (0.17, 0.29, 0.33), 0.3, **{'Coat Weight': 0.5, 'Coat Roughness': 0.12}), 'ShaderNodeTexNoise', 90, 0.03, 0.001), 0.26, 0.46, 7)
chrome = smudged(mat('chrome', (0.75, 0.76, 0.77), 0.15, **{'Metallic': 1.0}), 0.08, 0.24, 30)
dark = mat('gap', (0.01, 0.01, 0.012), 0.8)
box('door', (1.0, 0.05, 1.60), (0, 0.025, 0.455), enamel, 0.010)
box('freezer', (1.0, 0.05, 0.9), (0, 0.025, -0.803), enamel, 0.010)
box('gap', (1.0, 0.02, 0.05), (0, 0.045, -0.35), dark, 0)
box('handle', (0.80, 0.016, 0.018), (0, -0.040, -0.415), chrome, 0.007)
for sx in (-0.34, 0.34):
    box('post', (0.018, 0.045, 0.014), (sx, -0.018, -0.415), chrome, 0.004)


def magnet(parent, loc, color, R=0.0085):
    m = lathe('magnet', [(0, 0.0065), (R - 0.0025, 0.0065), (R - 0.0006, 0.0058), (R, 0.004), (R, 0), (0, 0)], mat('magnet', color, 0.22, **{'Coat Weight': 0.6}), parent, 64)
    m.location, m.rotation_euler = loc, (math.pi / 2, 0, 0)
    return m


def curl(a, side=1.0):
    return lambda u, v: 0.0006 + a * (max(0, 0.62 - v) ** 2 * 1.6 + side * max(0, (u - 0.55)) ** 2 * (1 - v) * 1.5)


# falling: how far each layer fans out from the one behind it, and how far the notes tip (the plan stays nearly flat behind them) and turn
OUT, TIP, TURN = [float(v) for v in os.environ.get('BK_FAN', '0.045,20,0.1').split(',')]


class Paper:
    """A sheet with its magnet, hanging from its top edge at (x, z) on the door."""
    def __init__(self, file, w, h, x, z, layer, tilt, a, mcol, key, coat=0.0):
        self.x, self.z, self.y, self.tilt, self.h, self.w = x, z, -0.0047 * layer, math.radians(tilt), h, w
        self.layer = layer
        self.root = group((x, self.y, z), (0, self.tilt, 0))
        self.s = sheet(file, w, h, picture(file, file + '.png', 0.62, coat), self.root, curl(a, 1 if key % 2 else 0.2))
        self.s.location = (0, 0, -h / 2 + 0.012)
        self.m = magnet(self.root, (0, -0.0008, 0), mcol)
        r = random.Random(key)
        self.r = [r.uniform(-1, 1) for _ in range(8)]

    def at_rest(self):
        self.root.location, self.root.rotation_euler = (self.x, self.y, self.z), (0, self.tilt, 0)

    def arrive(self, t):
        """t from 0 to 1: it is pushed on from the camera side, top edge first."""
        k = 1 - (1 - min(1, max(0, t))) ** 2
        self.root.location = (self.x + (1 - k) * 0.05 * self.r[0], self.y - (1 - k) * 0.16, self.z - (1 - k) * 0.10)
        self.root.rotation_euler = (math.radians(-38) * (1 - k), self.tilt + (1 - k) * 0.5 * self.r[1], 0)

    def fall(self, t):
        """t in seconds after letting go: paper falls with drag and slips from side to side."""
        if t <= 0:
            return self.at_rest()
        vt = 1.55                                       # all at one speed: tipped sheets cut through each other when one overtakes
        tau = vt / 9.81
        d = vt * (t - tau * (1 - math.exp(-t / tau)))
        sway = math.sin(t * (7.5 + 2 * self.r[3]) + self.r[4]) - math.sin(self.r[4])
        self.root.location = (self.x + 0.045 * sway * min(1, t * 4) + 0.08 * self.r[5] * t, self.y - 0.012 * min(1, t * 12) - self.layer * OUT * min(1, t * 7) - 0.16 * t, self.z - d)
        self.root.rotation_euler = (math.radians(-TIP if self.layer else -4) * min(1, t * 2.6), self.tilt + 0.55 * sway * min(1, t * 3), TURN * self.r[5] * t)


RED, YEL, BLK, WHT, GRN = (0.60, 0.04, 0.02), (0.82, 0.55, 0.06), (0.02, 0.02, 0.022), (0.85, 0.85, 0.82), (0.05, 0.30, 0.10)
plan = Paper('p2-planner', 0.285, 0.3254, -0.0825, 0.160, 0, -0.8, 0.006, RED, 1)
receipt = Paper('p2-receipt', 0.130, 0.2665, 0.146, 0.160, 0, 1.4, 0.007, GRN, 3)
N = 0.120
notes = [Paper(f, w, h, x, z, k + 1, tilt, 0.0045, col, 10 + k) for k, (f, w, h, x, z, tilt, col) in enumerate([
    ('p2-note-pizza', N, N, -0.160, 0.112, -6, BLK),
    ('p2-note-cereal', N, N, 0.002, 0.104, 7, RED),
    ('p2-note-leftovers', N, N, -0.080, 0.075, 3, WHT),
    ('p2-note-toast', N, N, -0.166, 0.004, 8, YEL),
    ('p2-note-tired', N, N, 0.020, -0.018, -5, BLK),
    ('p2-note-eggs', N, N, -0.150, -0.076, -7, RED),
    ('p2-menu', 0.128, 0.1707, -0.056, -0.022, 4, WHT)])]
new = Paper('p2-sheet', 0.297, 0.4604, -0.018, 0.210, 3, -0.7, 0.006, RED, 5)

# ---- a kitchen window to the left throws the light; its frame throws a soft cross on the door ----
key = area((-1.35, -1.75, 1.15), (0, 0, 0), 105, 0.16, (1.0, 0.90, 0.76))
wood = mat('window frame', (0.5, 0.5, 0.5), 0.6)
d = Vector((1.35, 1.75, -1.15)).normalized()
c = Vector((-1.35, -1.75, 1.15)) + d * 0.95
rot = d.to_track_quat('Z', 'Y')
for off, size in (((0.10, 0, 0), (0.030, 0.9, 0.01)), ((0, 0.16, 0), (0.9, 0.030, 0.01)), ((-0.42, 0, 0), (0.24, 1.2, 0.01)), ((0.47, 0, 0), (0.24, 1.2, 0.01))):
    b = box('window', size, (0, 0, 0), wood, 0); b.rotation_mode, b.rotation_quaternion = 'QUATERNION', rot; b.location = c + rot @ Vector(off)
area((1.6, -2.2, 0.8), (0, 0, 0), 11, 1.8, (0.80, 0.88, 1.0))
area((0, -2.6, -0.5), (0, 0, 0), 5, 2.0, (1.0, 0.93, 0.85))
world((0.03, 0.03, 0.03), 1.0)
scene.view_settings.look = 'AgX - High Contrast'
scene.view_settings.exposure = 0.0

cam = camera(80)
dist = 1.9
cam.location = (0, -dist, 0)
cam.data.sensor_height = 24
cam.data.lens = dist * 24 / (VW * 16 / 9)
look(cam, (0, 0, 0))


def show(p, on):
    for o in (p.s, p.m):
        o.hide_render = not on


def place(f):
    t = lambda k: (f - DROP - k) / 24
    for i, p in enumerate(notes):
        if f < DROP:
            p.arrive((f - (NOTE_AT[i] - 5)) / 5)
        else:
            p.fall(t(0.25 * (6 - i)))
    plan.fall(t(4.5)) if f >= DROP else plan.at_rest()
    # the new sheet comes up from below and squares itself under its magnet
    k = smooth((f - (SHEET - 15)) / 14)
    new.root.location = (new.x - 0.05 * (1 - k), new.y - 0.045 * (1 - k), new.z - 0.95 * (1 - k))
    new.root.rotation_euler = (math.radians(-9) * (1 - k), new.tilt + 0.16 * (1 - k), 0)
    j = min(1, max(0, (f - (SHEET - 4)) / 4))                       # its magnet lands last
    new.m.location = (0.03 * (1 - j), -0.0008 - 0.14 * (1 - j) ** 1.6, -0.05 * (1 - j))


for f in range(0, 232):
    place(f)
    for p in notes + [plan, new]:
        p.root.keyframe_insert('location', frame=f); p.root.keyframe_insert('rotation_euler', frame=f)
    new.m.keyframe_insert('location', frame=f)
scene.render.motion_blur_shutter = 0.5
MOVING = [(a - 5, a) for a in NOTE_AT] + [(DROP, DROP + 26), (SHEET - 15, SHEET)]


def pose(f):
    scene.frame_set(f)
    scene.render.use_motion_blur = any(a <= f < b for a, b in MOVING)
    for i, p in enumerate(notes):
        show(p, NOTE_AT[i] - 5 < f < DROP + 28)
    show(plan, f < DROP + 28)
    show(new, f > SHEET - 15)
    new.m.hide_render = f <= SHEET - 4


# BK_CHECK=110,122:151 lists every pair of papers or magnets that cut into each other on those frames, and renders nothing
if os.environ.get('BK_CHECK'):
    from mathutils.bvhtree import BVHTree
    for f in frame_list(os.environ['BK_CHECK']):
        pose(f); dg = bpy.context.evaluated_depsgraph_get(); trees = []
        for p in [plan, receipt] + notes:
            for o in (p.s, p.m):
                e = o.evaluated_get(dg); me = e.to_mesh()
                trees.append((p, o.name, BVHTree.FromPolygons([e.matrix_world @ v.co for v in me.vertices], [q.vertices[:] for q in me.polygons])))
        print('CHECK', f, [(a[1], b[1]) for i, a in enumerate(trees) for b in trees[i + 1:] if a[0] is not b[0] and a[2].overlap(b[2])])
    sys.stdout.flush(); os._exit(0)
run(pose)
