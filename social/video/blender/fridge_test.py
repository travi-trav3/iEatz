# Photoreal feasibility test: a fridge shelf, built and lit entirely in code, rendered with Cycles.
# Usage: python fridge_test.py <out.png> [width] [samples]
# Everything in the frame is geometry made here. No downloaded models, no photographs.
import bpy, sys, math, random, time
from mathutils import Vector

out = sys.argv[1]
W = int(sys.argv[2]) if len(sys.argv) > 2 else 540
SAMPLES = int(sys.argv[3]) if len(sys.argv) > 3 else 64
random.seed(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = SAMPLES
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.render.resolution_x, scene.render.resolution_y = W, int(W * 16 / 9)
scene.render.resolution_percentage = 100
scene.render.filepath = out
scene.render.image_settings.file_format = 'PNG'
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


# ---- materials ----
plastic = mat('fridge plastic', (0.86, 0.88, 0.88), 0.35)
glass = mat('shelf glass', (0.85, 0.95, 0.93), 0.03, **{'Transmission Weight': 1.0, 'IOR': 1.5})
jar_glass = mat('jar glass', (1, 1, 1), 0.02, **{'Transmission Weight': 1.0, 'IOR': 1.5})
brine = mat('brine', (0.72, 0.80, 0.35), 0.0, **{'Transmission Weight': 1.0, 'IOR': 1.34})
pickle = mat('pickle', (0.16, 0.26, 0.05), 0.4, **{'Subsurface Weight': 0.3, 'Coat Weight': 0.3})
lid = mat('lid', (0.80, 0.62, 0.20), 0.3, **{'Metallic': 1.0})
lemon = mat('lemon', (0.93, 0.72, 0.05), 0.42, **{'Subsurface Weight': 0.25, 'Coat Weight': 0.2})
tomato = mat('tomato', (0.62, 0.03, 0.02), 0.18, **{'Subsurface Weight': 0.35, 'Coat Weight': 0.6})
ceramic = mat('ceramic', (0.93, 0.92, 0.89), 0.12, **{'Coat Weight': 0.5})
carton = mat('carton', (0.95, 0.95, 0.94), 0.45, **{'Coat Weight': 0.25})
carton_blue = mat('carton blue', (0.03, 0.16, 0.48), 0.4, **{'Coat Weight': 0.3})
card = mat('cardboard', (0.50, 0.34, 0.17), 0.85)

# bump on the lemon so it is not a billiard ball
nt = lemon.node_tree
noise = nt.nodes.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 90
bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
nt.links.new(bump.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])

# ---- the compartment ----
box('back', (1.6, 0.02, 1.6), (0, 0.42, 0.6), plastic, 0)
box('left', (0.02, 0.9, 1.6), (-0.62, 0, 0.6), plastic, 0)
box('right', (0.02, 0.9, 1.6), (0.62, 0, 0.6), plastic, 0)
box('ceiling', (1.6, 0.9, 0.02), (0, 0, 1.1), plastic, 0)
box('shelf', (1.22, 0.74, 0.012), (0, 0.04, 0.30), glass, 0.002)
box('shelf rim', (1.22, 0.014, 0.022), (0, -0.33, 0.30), plastic, 0.003)
box('upper shelf', (1.22, 0.74, 0.012), (0, 0.04, 0.82), glass, 0.002)
box('drawer', (1.2, 0.7, 0.26), (0, 0.04, 0.12), plastic, 0.01)

# ---- props ----
box('milk', (0.16, 0.16, 0.36), (-0.42, 0.20, 0.49), carton, 0.006)
box('milk band', (0.162, 0.162, 0.10), (-0.42, 0.20, 0.47), carton_blue, 0.004)
box('pizza box', (0.30, 0.30, 0.04), (-0.40, -0.17, 0.326), card, 0.004)

# pickle jar: glass shell, brine, pickles, lid
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.075, depth=0.20, location=(0.40, 0.10, 0.41))
jar = add(bpy.context.object, jar_glass)
jar.modifiers.new('wall', 'SOLIDIFY').thickness = 0.006
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.066, depth=0.17, location=(0.40, 0.10, 0.40))
add(bpy.context.object, brine)
for i in range(5):
    a = i * 1.26
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.024, location=(0.40 + math.cos(a) * 0.035, 0.10 + math.sin(a) * 0.035, 0.40 + (i % 2) * 0.012))
    p = add(bpy.context.object, pickle); p.scale = (1, 1, 2.9); p.rotation_euler = (random.uniform(-0.2, 0.2), random.uniform(-0.2, 0.2), 0)
bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.079, depth=0.03, location=(0.40, 0.10, 0.525))
add(bpy.context.object, lid)

bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.042, location=(0.22, -0.20, 0.346))
lm = add(bpy.context.object, lemon); lm.scale = (1.25, 1, 1)
for x, y in [(0.02, -0.24), (0.11, -0.17)]:
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.045, location=(x + 0.25, y - 0.02, 0.349))
    t = add(bpy.context.object, tomato); t.scale = (1, 1, 0.86)

# a bowl of spinach: every leaf is its own bent mesh with light passing through it
bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=0.17, location=(0.02, 0.12, 0.475))
bowl = bpy.context.object
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
for v in bowl.data.vertices:
    v.select = v.co.z > 0.02
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.delete(type='VERT'); bpy.ops.object.mode_set(mode='OBJECT')
bowl.modifiers.new('wall', 'SOLIDIFY').thickness = 0.008
add(bowl, ceramic)

leaf_mats = []
for i, g in enumerate([(0.012, 0.085, 0.012), (0.02, 0.12, 0.018), (0.008, 0.06, 0.008), (0.03, 0.15, 0.02)]):
    m = mat(f'leaf{i}', g, 0.38, **{'Subsurface Weight': 0.2, 'Coat Weight': 0.15})
    m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value = (0.02, 0.05, 0.01)
    leaf_mats.append(m)
for i in range(110):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=8, y_subdivisions=12, size=1)
    lf = bpy.context.object
    L, Wd = random.uniform(0.07, 0.11), random.uniform(0.045, 0.065)
    curl = random.uniform(-0.5, 0.9)
    for v in lf.data.vertices:
        u, t = v.co.x * 2, v.co.y * 2                      # -1..1
        width = math.sqrt(max(0.0, 1 - t * t)) * (0.75 + 0.25 * t)
        v.co.x = u * width * Wd / 2
        v.co.y = t * L / 2
        v.co.z = (t * t) * 0.012 * curl + (u * u) * 0.006 - abs(u) * 0.002
    r = random.uniform(0, 0.13); a = random.uniform(0, math.tau)
    lf.location = (0.02 + math.cos(a) * r, 0.12 + math.sin(a) * r, 0.47 + random.uniform(-0.03, 0.06) - r * 0.25)
    lf.rotation_euler = (random.uniform(-0.9, 0.9), random.uniform(-0.9, 0.9), random.uniform(0, math.tau))
    lf.modifiers.new('thick', 'SOLIDIFY').thickness = 0.0012
    sub = lf.modifiers.new('sub', 'SUBSURF'); sub.levels = sub.render_levels = 1
    add(lf, random.choice(leaf_mats))

# ---- light: the bulb in the ceiling, plus a little cool spill from the kitchen ----
bpy.ops.object.light_add(type='AREA', location=(0, 0.05, 1.07))
bulb = bpy.context.object
bulb.data.energy, bulb.data.size, bulb.data.color = 38, 0.45, (1.0, 0.95, 0.86)
bpy.ops.object.light_add(type='AREA', location=(-0.9, -2.0, 0.9), rotation=(math.radians(70), 0, math.radians(-25)))
fill = bpy.context.object
fill.data.energy, fill.data.size, fill.data.color = 10, 1.5, (0.72, 0.82, 1.0)
world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.006, 0.008, 0.012, 1)

# ---- camera: a longish lens, wide open, focused on the spinach ----
bpy.ops.object.camera_add(location=(0.0, -2.05, 0.66))
cam = bpy.context.object
target = Vector((0.0, 0.05, 0.50))
cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
cam.data.lens = 36
cam.data.sensor_fit = 'VERTICAL'
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = (Vector((0.02, 0.0, 0.5)) - cam.location).length
cam.data.dof.aperture_fstop = 2.2
scene.camera = cam

t0 = time.time()
bpy.ops.render.render(write_still=True)
print(f'RENDER_SECONDS {time.time() - t0:.1f} at {W}x{int(W * 16 / 9)} with {SAMPLES} samples')
