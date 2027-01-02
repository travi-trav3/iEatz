# Soft things for C3, settled once by Blender's cloth solver and cached: seat cushion with two dents, back cushions, throw blanket.
#   python c3_sim.py <out folder>        writes <out folder>/couch.npz
from bkit import *
import numpy as np
os.makedirs(args.out, exist_ok=True); scene.render.fps = 24


def soft_box(name, size, step, loc, rot=(0, 0, 0)):
    """A closed box of even cells; its flat shape is kept as the fabric's own coordinates."""
    v, f = [], []; hx, hy, hz = [s / 2 for s in size]; n = [max(2, round(s / step)) for s in size]
    for ax, (a, b) in ((0, (1, 2)), (1, (0, 2)), (2, (0, 1))):
        for sg in (-1, 1):
            k0 = len(v); na, nb = n[a], n[b]
            for j in range(nb + 1):
                for i in range(na + 1):
                    p = [0, 0, 0]; p[ax] = sg * (hx, hy, hz)[ax]; p[a] = ((i / na) * 2 - 1) * (hx, hy, hz)[a]; p[b] = ((j / nb) * 2 - 1) * (hx, hy, hz)[b]; v.append(p)
                    if i and j: q = k0 + j * (na + 1) + i; f.append((q - na - 2, q - na - 1, q, q - 1))
    o = mesh(name, v, f, paper); o.location, o.rotation_euler = loc, rot; rest = np.array([c.co[:] for c in o.data.vertices]); return o, rest


def cloth(o, pressure=0, shrink=0.0, tension=18, bending=0.6, mass=0.35, self_=False, quality=7, dist=0.004, internal=False):
    c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality, s.mass, s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness, s.shrink_min = quality, mass, tension, tension, tension * 0.5, bending, shrink
    s.tension_damping = s.compression_damping = 12; s.air_damping = 3
    if pressure: s.use_pressure, s.uniform_pressure_force = True, pressure
    c.collision_settings.distance_min = dist; c.collision_settings.use_self_collision = self_; c.collision_settings.self_distance_min = 0.004; c.collision_settings.collision_quality = 3; c.point_cache.frame_end = 200; return c


def solid(o, outer=0.004, fr=20):
    o.modifiers.new('col', 'COLLISION'); o.collision.thickness_outer, o.collision.cloth_friction = outer, fr; return o


def result(o):
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); a = np.array([(o.matrix_world @ v.co)[:] for v in m.vertices]); e.to_mesh_clear(); return a


def faces(o): return np.array([p.vertices[:] for p in o.data.polygons])


out = {}; t0 = time.time()
# 1. the seat: pressed by two people who are not in the picture
seat, r0 = soft_box('seat', (1.90, 0.80, 0.16), 0.0125, (0, -0.22, -0.08)); cloth(seat, float(os.environ.get('PS', 30)), -0.035, 15, 1.2)
solid(box('base', (2.4, 1.2, 0.1), (0, -0.22, -0.215), paper, 0), 0.002); solid(box('rear', (2.4, 0.1, 0.5), (0, 0.235, 0), paper, 0), 0.002)
for sx, rz in ((-1, 0.12), (1, -0.10)):
    for dx in (-0.075, 0.075):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=32, radius=1); p = bpy.context.object; p.scale = (0.115, 0.175, 0.105); p.rotation_euler = (0, 0, rz); p.location = (sx * 0.305 + dx, -0.245, 0.30); solid(p, 0.004, 5)
        p.keyframe_insert('location', frame=12); p.location.z = 0.022; p.keyframe_insert('location', frame=40); p.keyframe_insert('location', frame=80)
for f in range(1, 65): scene.frame_set(f)
out['seat_v'], out['seat_f'], out['seat_r'] = result(seat), faces(seat), r0; print('seat', time.time() - t0, out['seat_v'][:, 2].max(), flush=True)
top = lambda x, y: out['seat_v'][(np.hypot(out['seat_v'][:, 0] - x, out['seat_v'][:, 1] - y) < 0.02), 2].max(); print('centre', top(0, -0.3), 'dent', top(0.335, -0.22), 'front', top(0, -0.5), flush=True)
for o in list(scene.objects): bpy.data.objects.remove(o)
# 2. the back cushion, slumped against the backrest
zt = float(top(0, -0.05)); solid(box('seat top', (2.4, 1.4, 0.1), (0, 0, zt - 0.055), paper, 0), 0.002); b = box('backrest', (2.4, 0.1, 1.4), (0, 0, 0), paper, 0); b.location, b.rotation_euler = (0, 0.285, 0.5), (math.radians(-11), 0, 0); solid(b, 0.002)
for k, sx in enumerate((0,)):                                                   # one long cushion: a seam in the middle of the frame pulled the eye
    o, r = soft_box(f'back{k}', (1.80, 0.15, 0.50), 0.0125, (sx * 0.384, 0.085, zt + 0.262), (math.radians(-10), 0.0, 0)); cloth(o, float(os.environ.get('PB', 60)), -0.045, 12, 0.8); vg = o.vertex_groups.new(name='pin'); vg.add([int(i) for i in np.where(r[:, 1] > 0.07)[0]], 1.0, 'REPLACE'); o.modifiers['cloth'].settings.vertex_group_mass = 'pin'; out[f'back{k}_r'] = r; out[f'back{k}_f'] = faces(o)
for f in range(1, 61): scene.frame_set(f)
for k in (0,): out[f'back{k}_v'] = result(scene.objects[f'back{k}'])
print('backs', time.time() - t0, out['back0_v'][:, 2].max(), out['back0_v'][:, 1].min(), flush=True)
for o in list(scene.objects): bpy.data.objects.remove(o)
# 3. the throw, dropped over the front edge
s = mesh('seat', out['seat_v'].tolist(), out['seat_f'].tolist(), paper); solid(s, 0.004, 30); solid(box('floor', (3, 3, 0.1), (0, -0.5, -0.50), paper, 0), 0.004)
W, L, st = 0.86, 0.62, 0.009; nx, ny = round(W / st), round(L / st); v, f = [], []
for j in range(ny + 1):
    for i in range(nx + 1):
        x, y = (i / nx - 0.5) * W, (j / ny - 0.5) * L; fold = 0.020 * math.sin(x * 31 + 1.5 * math.sin(y * 6)) * smooth((abs(x + 0.20) - 0.09) / 0.10); fold = fold * smooth((0.28 - y) / 0.14) + 0.55 * abs(fold) * smooth((y - 0.14) / 0.14); v.append((x * 0.84, y, fold))
        if i and j: q = j * (nx + 1) + i; f.append((q - nx - 2, q - nx - 1, q, q - 1))
me = bpy.data.meshes.new('throw'); me.from_pydata(v, [], f); o = bpy.data.objects.new('throw', me); scene.collection.objects.link(o); o.location = (0.335, -0.772, 0.008); o.rotation_euler = (0, 0, 0.13); vg = o.vertex_groups.new(name='pin'); vg.add([i for i, c in enumerate(v) if c[1] > L / 2 - 0.02], 1.0, 'REPLACE')
cloth(o, 0, 0, 14, 2.2, 0.5, True, 8, 0.005); o.modifiers['cloth'].settings.vertex_group_mass = 'pin'
for g in range(1, 76): scene.frame_set(g)
out['throw_v'], out['throw_f'], out['throw_n'] = result(o), faces(o), np.array([nx + 1, ny + 1]); out['throw_r'] = np.array([((i / nx - 0.5) * W, (j / ny - 0.5) * L, 0) for j in range(ny + 1) for i in range(nx + 1)])
print('throw', time.time() - t0, out['throw_v'].min(0), out['throw_v'].max(0), flush=True)
np.savez_compressed(os.path.join(args.out, 'couch.npz'), **out); sys.stdout.flush(); os._exit(0)
