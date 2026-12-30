# Shared Blender kit for the photoreal shorts: render setup, materials, mesh helpers, props, frame driver.
# Everything in frame is geometry made here. The only photographs are the app's own recipe photos,
# printed on paper props (the print images come from src/Prints.jsx through Remotion).
# Grown out of the fridge test scene.
#
# Every film script ends in run(pose, plan). Command line, the same for each film:
#   python p1_sauce_shelf.py <out folder> --frames 0,40,120 --w 1080 --samples 64     a few stills
#   python p1_sauce_shelf.py <out folder> --frames 0:192:4 --w 270 --samples 12       a preview pass
# Frames already in the folder are skipped, so the same command resumes after an interruption.
import argparse, math, os, random, sys, time
import bpy, bmesh
from mathutils import Matrix, Quaternion, Vector, noise

ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('--frames', default='0'); ap.add_argument('--w', type=int, default=270)
ap.add_argument('--samples', type=int, default=12)
args = ap.parse_args()
HERE = os.path.dirname(os.path.abspath(__file__))
PRINTS = os.path.join(HERE, 'prints')
random.seed(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
scene.cycles.device = 'CPU'
try:
    prefs.compute_device_type = 'METAL'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = d.type == 'METAL'
    if any(d.use for d in prefs.devices) and not os.environ.get('BK_CPU'):   # BK_CPU=1: layout checks while the GPU is busy (two GPU jobs run out of memory)
        scene.cycles.device = 'GPU'
except TypeError:
    pass
if os.environ.get('BK_CPU'):
    scene.render.threads_mode, scene.render.threads = 'FIXED', 4
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.max_bounces = 10
scene.cycles.transmission_bounces = 10
scene.cycles.sample_clamp_indirect = 6
scene.render.resolution_x, scene.render.resolution_y = args.w, round(args.w * 16 / 9 / 2) * 2
scene.render.image_settings.file_format = 'PNG'
scene.render.use_persistent_data = True
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'


def mat(name, color, rough=0.5, **kw):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    for k, v in kw.items():
        b.inputs[k].default_value = v
    return m


def add(obj, material=None, smooth=True):
    if material:
        obj.data.materials.append(material)
    if smooth and hasattr(obj.data, 'polygons'):
        for p in obj.data.polygons:
            p.use_smooth = True
    return obj


def box(name, size, loc, material, bevel=0.004):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        mod = o.modifiers.new('bevel', 'BEVEL')
        mod.width, mod.segments = bevel, 3
    return add(o, material, smooth=False)


# ---- shader helpers ----
def texture(m, kind, scale, **props):
    n = m.node_tree.nodes
    tex = n.new(kind)
    tex.inputs['Scale'].default_value = scale
    for k, v in props.items():
        setattr(tex, k, v)
    m.node_tree.links.new(n.new('ShaderNodeTexCoord').outputs['Object'], tex.inputs['Vector'])
    return tex


def bumpy(m, kind, scale, strength, distance=0.001, output=0):
    n, l = m.node_tree.nodes, m.node_tree.links
    b = n.new('ShaderNodeBump')
    b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = strength, distance
    l.new(texture(m, kind, scale).outputs[output], b.inputs['Height'])
    l.new(b.outputs['Normal'], n['Principled BSDF'].inputs['Normal'])
    return m


def mottled(m, c1, c2, scale):
    # drift between two colours so nothing is one flat paint chip
    n, l = m.node_tree.nodes, m.node_tree.links
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.35, 0.68
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*c1, 1), (*c2, 1)
    l.new(texture(m, 'ShaderNodeTexNoise', scale).outputs[0], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return m


def smudged(m, lo, hi, scale):
    # uneven shine: wiped patches, fingerprints, general use
    n, l = m.node_tree.nodes, m.node_tree.links
    r = n.new('ShaderNodeMapRange')
    r.inputs['From Min'].default_value, r.inputs['From Max'].default_value = 0.35, 0.70
    r.inputs['To Min'].default_value, r.inputs['To Max'].default_value = lo, hi
    l.new(texture(m, 'ShaderNodeTexNoise', scale).outputs[0], r.inputs['Value'])
    l.new(r.outputs[0], n['Principled BSDF'].inputs['Roughness'])
    return m


def speckled(m, base, speck, scale, size):
    n, l = m.node_tree.nodes, m.node_tree.links
    ramp = n.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = size, size + 0.05
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (*speck, 1), (*base, 1)
    l.new(texture(m, 'ShaderNodeTexNoise', scale).outputs[0], ramp.inputs['Fac'])
    l.new(ramp.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    return m


def lets_light_through(m, tint):
    # clear sheets pass light on to what is behind them instead of casting a solid shadow
    n, l = m.node_tree.nodes, m.node_tree.links
    clear = n.new('ShaderNodeBsdfTransparent'); clear.inputs['Color'].default_value = (*tint, 1)
    ms = n.new('ShaderNodeMixShader')
    l.new(n.new('ShaderNodeLightPath').outputs['Is Shadow Ray'], ms.inputs[0])
    l.new(n['Principled BSDF'].outputs[0], ms.inputs[1]); l.new(clear.outputs[0], ms.inputs[2])
    l.new(ms.outputs[0], n['Material Output'].inputs['Surface'])
    return m


# ---- mesh helpers ----
def mesh(name, verts, faces, material, parent=None, sharp=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.parent = parent
    add(o, material)
    if sharp:
        me.set_sharp_from_angle(angle=math.radians(sharp))
    return o


def lathe(name, profile, material, parent=None, seg=96, shape=None, sharp=40):
    # spin a (radius, height) outline around z; shape(point, angle) can then push points about
    verts, faces = [], []
    for r, z in profile:
        for k in range(seg):
            a = math.tau * k / seg
            p = Vector((r * math.cos(a), r * math.sin(a), z))
            verts.append(shape(p, a) if shape else p)
    for j in range(len(profile) - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            faces.append((j * seg + k, j * seg + k2, (j + 1) * seg + k2, (j + 1) * seg + k))
    return mesh(name, verts, faces, material, parent, sharp)


def group(loc, rot=(0, 0, 0)):
    e = bpy.data.objects.new('group', None)
    scene.collection.objects.link(e)
    e.location, e.rotation_euler = loc, rot
    return e


def settle(root, obj, floor):
    # lower or raise a tilted prop until its lowest point just touches the shelf
    m = root.rotation_euler.to_matrix()
    root.location.z = floor - min((m @ v.co).z for v in obj.data.vertices)


def text(body, size, material, parent, loc, font=None, wrap=None, taper=0.0):
    c = bpy.data.curves.new(body, 'FONT')
    c.body, c.size, c.align_x, c.align_y, c.extrude = body, size, 'CENTER', 'CENTER', 0.00012
    if font and os.path.exists(font):
        c.font = bpy.data.fonts.load(font, check_existing=True)
    o = bpy.data.objects.new(body, c)
    scene.collection.objects.link(o)
    if wrap:                                                 # bend the lettering around a jar of this radius
        bpy.context.view_layer.update()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(o)
        for v in me.vertices:
            a, r = v.co.x / wrap, wrap + v.co.z + taper * v.co.y
            v.co = Vector((math.sin(a) * r, -math.cos(a) * r, v.co.y))
        o = bpy.data.objects.new(body, me)
        scene.collection.objects.link(o)
    else:
        o.rotation_euler = (math.pi / 2, 0, 0)
    o.parent, o.location = parent, loc
    o.data.materials.clear(); o.data.materials.append(material)
    return o


ROUNDED = '/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf'
HAND = '/System/Library/Fonts/Supplemental/Bradley Hand Bold.ttf'

# ---- materials ----
plastic = smudged(mottled(bumpy(mat('fridge plastic', (0.80, 0.82, 0.82), 0.38), 'ShaderNodeTexNoise', 420, 0.06, 0.0006),
                          (0.735, 0.745, 0.735), (0.81, 0.825, 0.82), 5), 0.26, 0.52, 14)
slot_dark = mat('vent slot', (0.03, 0.035, 0.04), 0.6)
glass = lets_light_through(smudged(mat('shelf glass', (0.85, 0.95, 0.93), 0.03, **{'Transmission Weight': 1.0, 'IOR': 1.5}), 0.01, 0.16, 11), (0.86, 0.93, 0.91))
crisper = lets_light_through(smudged(mat('crisper plastic', (0.93, 0.97, 0.98), 0.1, **{'Transmission Weight': 1.0, 'IOR': 1.25}), 0.05, 0.20, 16), (0.88, 0.91, 0.92))
jar_glass = mat('jar glass', (0.97, 1, 0.98), 0.01, **{'Transmission Weight': 1.0, 'IOR': 1.5})
brine = mat('brine', (0.86, 0.90, 0.55), 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.34})
water = mat('water', (1, 1, 1), 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.33})
pickle = mottled(mat('pickle', (0.2, 0.25, 0.05), 0.35), (0.10, 0.15, 0.025), (0.27, 0.31, 0.07), 45)
lid = bumpy(mat('lid', (0.78, 0.60, 0.24), 0.28, **{'Metallic': 1.0}), 'ShaderNodeTexNoise', 60, 0.08)
lemon = bumpy(mottled(mat('lemon', (0.9, 0.6, 0.03), 0.38, **{'Subsurface Weight': 0.15, 'Subsurface Scale': 0.004, 'Coat Weight': 0.12, 'Coat Roughness': 0.25}),
                      (0.80, 0.50, 0.015), (0.88, 0.62, 0.035), 22), 'ShaderNodeTexVoronoi', 330, 0.35, 0.0012)
tomato = mottled(mat('tomato', (0.6, 0.03, 0.01), 0.22, **{'Subsurface Weight': 0.2, 'Subsurface Scale': 0.004, 'Coat Weight': 0.15, 'Coat Roughness': 0.05}),
                 (0.50, 0.018, 0.008), (0.64, 0.05, 0.012), 26)
stem_green = mottled(mat('stem', (0.08, 0.16, 0.02), 0.6), (0.05, 0.12, 0.015), (0.14, 0.22, 0.04), 200)
ceramic = speckled(smudged(bumpy(mat('stoneware', (0.76, 0.72, 0.64), 0.2, **{'Coat Weight': 0.25}), 'ShaderNodeTexNoise', 60, 0.10, 0.002), 0.18, 0.38, 20),
                   (0.76, 0.72, 0.64), (0.20, 0.12, 0.065), 210, 0.295)
clay = bumpy(mottled(mat('bare clay', (0.4, 0.25, 0.14), 0.7), (0.33, 0.195, 0.105), (0.47, 0.31, 0.18), 70), 'ShaderNodeTexNoise', 400, 0.2, 0.0006)
pulp = bumpy(mottled(mat('egg carton pulp', (0.5, 0.48, 0.43), 0.95), (0.43, 0.41, 0.37), (0.55, 0.53, 0.48), 130), 'ShaderNodeTexNoise', 480, 0.5, 0.0009)
juice = mottled(mat('orange juice', (0.9, 0.42, 0.02), 0.3, **{'Subsurface Weight': 0.4, 'Subsurface Scale': 0.01}), (0.86, 0.38, 0.015), (0.92, 0.47, 0.03), 18)
tub = mat('tub', (0.88, 0.88, 0.86), 0.32)
apple_skin = mottled(mat('apple', (0.5, 0.05, 0.03), 0.25, **{'Coat Weight': 0.2}), (0.42, 0.022, 0.018), (0.58, 0.30, 0.05), 24)
orange_skin = bumpy(mottled(mat('orange', (0.9, 0.33, 0.01), 0.42), (0.85, 0.28, 0.008), (0.92, 0.38, 0.015), 25), 'ShaderNodeTexVoronoi', 330, 0.35, 0.001)
carrot_skin = bumpy(mottled(mat('carrot', (0.85, 0.27, 0.02), 0.5), (0.78, 0.22, 0.015), (0.88, 0.33, 0.03), 40), 'ShaderNodeTexNoise', 120, 0.3, 0.001)
carton = bumpy(mat('carton', (0.90, 0.90, 0.88), 0.42, **{'Coat Weight': 0.15}), 'ShaderNodeTexNoise', 30, 0.08, 0.002)
carton_blue = mat('carton blue', (0.025, 0.13, 0.36), 0.42, **{'Coat Weight': 0.15})
cap_blue = mat('cap', (0.02, 0.10, 0.32), 0.3)
card = bumpy(mottled(mat('cardboard', (0.45, 0.29, 0.15), 0.85), (0.40, 0.255, 0.13), (0.49, 0.325, 0.175), 160), 'ShaderNodeTexNoise', 700, 0.25, 0.0005)
paper = bumpy(mat('paper', (0.86, 0.80, 0.66), 0.75), 'ShaderNodeTexNoise', 500, 0.12, 0.0004)
ink = mat('ink', (0.03, 0.035, 0.05), 0.6)
label_green = mat('label green', (0.045, 0.13, 0.05), 0.6)


def leaf_material():
    # veined surface that also glows a little when light comes through from behind
    m = mat('spinach', (0.02, 0.09, 0.012), 0.50, **{'Specular IOR Level': 0.28})
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = n['Principled BSDF']

    def math_node(op, a, b=0.0, c=0.0):
        x = n.new('ShaderNodeMath'); x.operation = op
        for i, val in enumerate((a, b, c)):
            if isinstance(val, (int, float)):
                x.inputs[i].default_value = val
            else:
                l.new(val, x.inputs[i])
        return x.outputs[0]
    at = n.new('ShaderNodeAttribute'); at.attribute_name = 'vein'
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(at.outputs['Vector'], sep.inputs[0])
    across, along, edge = sep.outputs
    rib = math_node('SUBTRACT', 1.0, math_node('MULTIPLY', across, 750.0)); rib = math_node('MAXIMUM', rib, 0.0)
    side = math_node('SINE', math_node('MULTIPLY', along, 640.0))
    side = math_node('POWER', math_node('MULTIPLY_ADD', side, 0.5, 0.5), 16.0)
    vein = math_node('MAXIMUM', rib, math_node('MULTIPLY', side, 0.45))
    rand = n.new('ShaderNodeObjectInfo').outputs['Random']
    blotch = texture(m, 'ShaderNodeTexNoise', 60).outputs[0]
    shade = n.new('ShaderNodeValToRGB')
    shade.color_ramp.elements[0].color, shade.color_ramp.elements[1].color = (0.008, 0.042, 0.007, 1), (0.034, 0.115, 0.014, 1)
    l.new(math_node('MULTIPLY_ADD', blotch, 0.5, math_node('MULTIPLY', rand, 0.55)), shade.inputs[0])
    mix = n.new('ShaderNodeMixRGB'); mix.inputs[2].default_value = (0.17, 0.30, 0.07, 1)
    l.new(math_node('MULTIPLY', vein, 0.6), mix.inputs[0]); l.new(shade.outputs[0], mix.inputs[1])
    l.new(mix.outputs[0], bsdf.inputs['Base Color'])
    b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = 0.5, 0.0006
    l.new(math_node('SUBTRACT', math_node('MULTIPLY', blotch, 0.8), vein), b.inputs['Height'])
    l.new(b.outputs[0], bsdf.inputs['Normal'])
    tr = n.new('ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = (0.10, 0.27, 0.025, 1)
    l.new(b.outputs[0], tr.inputs['Normal'])
    ms = n.new('ShaderNodeMixShader'); ms.inputs[0].default_value = 0.30
    l.new(bsdf.outputs[0], ms.inputs[1]); l.new(tr.outputs[0], ms.inputs[2])
    l.new(ms.outputs[0], n['Material Output'].inputs['Surface'])
    return m


def leaf_mesh(k, m, stalk):
    # a rounded, puckered baby spinach leaf with its stalk; carries vein coordinates for the shader
    rs = random.Random(100 + k)
    L, W2 = rs.uniform(0.054, 0.082), rs.uniform(0.024, 0.034)
    curl, cup, p1, p2 = rs.uniform(-0.6, 1.9), rs.uniform(0.05, 0.40), rs.uniform(0, 9), rs.uniform(0, 9)
    nx, ny = 14, 26
    pts, coords, fs = [], [], []
    peak = max((t / 100) ** 0.46 * (1 - t / 100) ** 0.50 for t in range(101))
    centre = lambda t: Vector((0.004 * math.sin(3 * t + p1), (t - 0.5) * L, -curl * L * (t - 0.45) ** 2))
    for j in range(ny + 1):
        t = j / ny
        half = W2 * t ** 0.46 * (1 - t) ** 0.50 / peak + 0.0006
        for i in range(nx + 1):
            u = 2 * i / nx - 1
            x = u * half
            ruffle = 0.0021 * abs(u) ** 2.2 * math.sin(t * 11 + (p1 if u > 0 else p2)) * math.sin(math.pi * t)
            pucker = 0.0030 * noise.noise(Vector((x * 70, t * L * 70, p1))) * min(1, abs(u) * 3)
            pts.append(centre(t) + Vector((x, 0, cup * abs(x) + ruffle + pucker)))
            coords.append((abs(x), t * L - 0.75 * abs(x), abs(u)))
            if i and j:
                q = j * (nx + 1) + i
                fs.append((q - nx - 2, q - nx - 1, q, q - 1))
    blade = len(fs)
    base, d, sl = centre(0), (centre(0) - centre(0.08)).normalized(), rs.uniform(0.012, 0.028)
    side = Vector((1, 0, 0)); up = d.cross(side).normalized()
    for j in range(6):
        c = base + d * (sl * j / 5 - 0.002) + up * 0.004 * (j / 5) ** 2
        for i in range(8):
            a = math.tau * i / 8
            pts.append(c + (side * math.cos(a) + up * math.sin(a)) * (0.0009 + 0.0004 * j / 5)); coords.append((0, 0, 0))
            if j:
                s0 = (nx + 1) * (ny + 1) + 8 * j
                fs.append((s0 - 8 + i, s0 - 8 + (i + 1) % 8, s0 + (i + 1) % 8, s0 + i))
    me = bpy.data.meshes.new(f'leaf{k}')
    me.from_pydata(pts, [], fs)
    me.materials.append(m); me.materials.append(stalk)
    for q, p in enumerate(me.polygons):
        p.use_smooth = True
        p.material_index = int(q >= blade)
    me.attributes.new('vein', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', [c for v in coords for c in v])
    return me


def tomato_top(r, R):
    return 0.84 * math.sqrt(max(0, R * R - r * r)) - 0.0095 * math.exp(-(r / 0.013) ** 2)




drop_mesh = lathe('drop', [(math.sin(math.pi * k / 16) if 0 < k < 16 else 0, -math.cos(math.pi * k / 16)) for k in range(17)], water, None, 20, None, None).data
bpy.data.objects.remove(bpy.data.objects['drop'])


def bead(parent, loc, normal, size, flat=0.5):
    d = bpy.data.objects.new('droplet', drop_mesh)
    scene.collection.objects.link(d)
    d.parent, d.location = parent, loc
    d.rotation_mode, d.rotation_quaternion = 'QUATERNION', normal.to_track_quat('Z', 'Y')
    d.scale = (size, size * random.uniform(0.9, 1.3), size * flat)


# ---- pictures printed on paper ----
def picture(name, file, rough=0.55, coat=0.0, emit=0.0):
    m = mat(name, (1, 1, 1), rough, **{'Coat Weight': coat, 'Coat Roughness': 0.12})
    n, l = m.node_tree.nodes, m.node_tree.links
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(PRINTS, file), check_existing=True)
    t.interpolation = 'Cubic'; t.extension = 'EXTEND'
    l.new(n.new('ShaderNodeTexCoord').outputs['UV'], t.inputs['Vector'])
    l.new(t.outputs['Color'], n['Principled BSDF'].inputs['Base Color'])
    if emit:
        l.new(t.outputs['Color'], n['Principled BSDF'].inputs['Emission Color'])
        n['Principled BSDF'].inputs['Emission Strength'].default_value = emit
    return m


def sheet(name, w, h, material, parent=None, bend=None, nx=24, ny=36, thick=0.00025):
    """A sheet of paper standing in the xz plane, facing -y, origin at its centre. bend(u, v) gives its
    lift off the surface in metres (u, v run 0 to 1 from the bottom left)."""
    pts, fs, uv = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            pts.append(((u - 0.5) * w, -(bend(u, v) if bend else 0), (v - 0.5) * h)); uv.append((u, v))
            if i and j:
                q = j * (nx + 1) + i
                fs.append((q - nx - 2, q - nx - 1, q, q - 1))
    me = bpy.data.meshes.new(name); me.from_pydata(pts, [], fs)
    lay = me.uv_layers.new(name='UVMap')
    for lp in me.loops:
        lay.data[lp.index].uv = uv[lp.vertex_index]
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(material)
    o = bpy.data.objects.new(name, me); scene.collection.objects.link(o); o.parent = parent
    s = o.modifiers.new('thick', 'SOLIDIFY'); s.thickness, s.offset, s.use_rim = thick, 1, False   # a rim rounds the shading and turns paper into foam board
    return o


def area(loc, target, energy, size, color=(1, 1, 1), size_y=None):
    d = bpy.data.lights.new('area', 'AREA'); d.energy, d.size, d.color = energy, size, color
    if size_y:
        d.shape, d.size_y = 'RECTANGLE', size_y
    o = bpy.data.objects.new('area', d); scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def world(color, strength=1.0):
    w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True
    b = w.node_tree.nodes['Background']
    b.inputs['Color'].default_value, b.inputs['Strength'].default_value = (*color, 1), strength
    return b


def camera(lens, fstop=None):
    d = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', d); scene.collection.objects.link(o)
    d.lens, d.sensor_fit = lens, 'VERTICAL'
    d.clip_start = 0.01
    if fstop:
        d.dof.use_dof, d.dof.aperture_fstop = True, fstop
    scene.camera = o
    return o


def look(cam, at):
    cam.rotation_euler = (Vector(at) - cam.location).to_track_quat('-Z', 'Y').to_euler()


def smooth(t):
    t = min(1, max(0, t)); return t * t * (3 - 2 * t)


# ---- props ----
def tomato_at(x, y, floor, R=0.040, rot=(0.4, -0.2, 0.4), ph=0.3, drops=40):
    def shape(p, a):
        r = math.hypot(p.x, p.y)
        k = 1 + max(0, p.z / R) ** 1.5 * 0.030 * math.cos(5 * a + ph) + 0.018 * noise.noise(p * 28 + Vector((ph * 9, 0, 0)))
        return Vector((p.x * k, p.y * k, tomato_top(r, R) if p.z > 0 else 0.84 * p.z))
    g = group((x, y, 0), rot)
    o = lathe('tomato', [(R * math.sin(math.pi * k / 96) if 0 < k < 96 else 0, -R * math.cos(math.pi * k / 96)) for k in range(97)], tomato, g, 128, shape, None)
    settle(g, o, floor)
    for s in range(6):
        a0, ln, lift = math.tau * s / 6 + random.uniform(-0.2, 0.2), random.uniform(0.020, 0.027), random.uniform(0.002, 0.009)
        pts, fs = [], []
        for j in range(13):
            t = j / 12
            r, half = 0.001 + ln * t, 0.0034 * (0.55 + 0.9 * t) * (1 - t) ** 0.8 + 0.0002
            aa = a0 + 0.25 * math.sin(t * 2.5 + s)
            zc = tomato_top(r, R) + 0.0014 + lift * t ** 3
            for q in (-1, 0, 1):
                pts.append((math.cos(aa) * r - math.sin(aa) * half * q, math.sin(aa) * r + math.cos(aa) * half * q, zc + abs(q) * 0.0008))
            if j:
                for q in (0, 1):
                    fs.append((3 * j - 3 + q, 3 * j - 2 + q, 3 * j + 1 + q, 3 * j + q))
        sp = mesh('sepal', pts, fs, stem_green, g)
        sp.modifiers.new('thick', 'SOLIDIFY').thickness = 0.0007
        sb = sp.modifiers.new('sub', 'SUBSURF'); sb.levels = sb.render_levels = 1
    st = lathe('stalk', [(0, 0.013), (0.0021, 0.0128), (0.0024, 0.011), (0.0017, 0.006), (0.0024, 0), (0, -0.001)], stem_green, g, 20, lambda p, a: p + Vector((0.12 * p.z, 0, 0)))
    st.location = (0, 0, tomato_top(0, R))
    skin = [v for v in o.data.vertices if v.co.z > -R * 0.35 and math.hypot(v.co.x, v.co.y) > 0.022]
    for v in random.sample(skin, drops):
        bead(g, v.co, v.normal, 0.0007 + 0.0024 * random.random() ** 2.5, 0.55)
    return g


def egg_carton(loc, rot=0.0, label='one dozen eggs'):
    g = group(loc, (0, 0, rot))
    for nm, size, z, bv in [('tray', (0.285, 0.10, 0.034), 0.017, 0.010), ('egg lid', (0.290, 0.105, 0.030), 0.050, 0.012), ('flange', (0.300, 0.114, 0.003), 0.0345, 0.001)]:
        box(nm, size, (0, 0, z), pulp, bv).parent = g
    for i in range(6):
        for j in range(2):
            d = lathe('dome', [(0.0225, 0), (0.0215, 0.006), (0.018, 0.0115), (0.011, 0.0145), (0, 0.0155)], pulp, g, 32, None, None)
            d.location = ((i - 2.5) * 0.046, (j - 0.5) * 0.047, 0.0615)
    box('egg label', (0.150, 0.0008, 0.026), (0, -0.0527, 0.0505), paper, 0).parent = g
    text(label, 0.0165, ink, g, (0, -0.0533, 0.0505), ROUNDED)
    return g


def wrap_label(g, R, z0, z1, m, half=1.05, rr=0.0004, n=48):
    pts = [(math.sin(t) * (R + rr), -math.cos(t) * (R + rr), z) for z in (z0, z1) for t in [(-half + 2 * half * k / n) for k in range(n + 1)]]
    return mesh('label', pts, [(k, k + 1, n + 2 + k, n + 1 + k) for k in range(n)], m, g)


def frame_list(spec):
    out = []
    for part in spec.split(','):
        if ':' in part:
            a = [int(v) for v in part.split(':')]
            out += list(range(a[0], a[1], a[2] if len(a) > 2 else 1))
        else:
            out.append(int(part))
    return out


def run(pose):
    os.makedirs(args.out, exist_ok=True)
    t0 = time.time(); n = 0
    print('Rendering on', scene.cycles.device, flush=True)
    for f in frame_list(args.frames):
        done = os.path.join(args.out, f'{f:04d}.png')
        if os.path.exists(done):
            continue
        pose(f)
        t1 = time.time()
        scene.render.filepath = os.path.join(args.out, f'part{os.getpid()}.png')
        bpy.ops.render.render(write_still=True)
        os.replace(scene.render.filepath, done)          # a frame only gets its number once it is complete
        n += 1
        print(f'FRAME {f} {time.time() - t1:.1f}s', flush=True)
    print(f'RENDER_SECONDS {time.time() - t0:.0f} for {n} frames at {args.w} wide, {args.samples} samples', flush=True)
    sys.stdout.flush(); os._exit(0)                      # bpy can crash while Python shuts down; the frames are already safe
