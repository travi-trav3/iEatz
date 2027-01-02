# Soft and loose things for C5, settled once by Blender's solvers and cached: the gym bag, the towel landing on it, the cereal that gets out.
#   python c5_sim.py ../out/c5_cache            writes gym.npz there (about a minute, on the CPU)
import sys
ONLY = sys.argv[3:] if len(sys.argv) > 3 else []; sys.argv = sys.argv[:2]
from bkit import *
import numpy as np
os.makedirs(args.out, exist_ok=True); scene.render.fps = 24
BAG = (-0.02, 0.19); CER = (0.178, -0.035); LAND = 11                            # where things stand; the towel first touches the bag around frame LAND


def soft_box(name, size, step, loc):
    v, f = [], []; h = [s / 2 for s in size]; n = [max(2, round(s / step)) for s in size]
    for ax, (a, b) in ((0, (1, 2)), (1, (0, 2)), (2, (0, 1))):
        for sg in (-1, 1):
            k0 = len(v); na, nb = n[a], n[b]
            for j in range(nb + 1):
                for i in range(na + 1):
                    p = [0, 0, 0]; p[ax] = sg * h[ax]; p[a] = (i / na * 2 - 1) * h[a]; p[b] = (j / nb * 2 - 1) * h[b]; v.append(p)
                    if i and j: q = k0 + j * (na + 1) + i; f.append((q - na - 2, q - na - 1, q, q - 1))
    o = mesh(name, v, f, paper); o.location = loc; return o, np.array([c.co[:] for c in o.data.vertices])


def cloth(o, pressure=0, shrink=0.0, tension=15, bending=0.6, mass=0.35, self_=False, quality=7, dist=0.004, end=200):
    c = o.modifiers.new('cloth', 'CLOTH'); s = c.settings; s.quality, s.mass, s.tension_stiffness, s.compression_stiffness, s.shear_stiffness, s.bending_stiffness, s.shrink_min = quality, mass, tension, tension, tension * 0.5, bending, shrink
    s.tension_damping = s.compression_damping = 12; s.air_damping = 2
    if pressure: s.use_pressure, s.uniform_pressure_force = True, pressure
    c.collision_settings.distance_min = dist; c.collision_settings.use_self_collision = self_; c.collision_settings.self_distance_min = 0.004; c.collision_settings.collision_quality = 3; c.collision_settings.friction = 80; c.point_cache.frame_end = end


def solid(o, outer=0.004, fr=20): o.modifiers.new('col', 'COLLISION'); o.collision.thickness_outer, o.collision.cloth_friction = outer, fr; return o
def result(o):
    bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); a = np.array([(o.matrix_world @ v.co)[:] for v in m.vertices]); e.to_mesh_clear(); return a
def faces(o): return np.array([p.vertices[:] for p in o.data.polygons])
def clear(): [bpy.data.objects.remove(o) for o in list(scene.objects)]


path = os.path.join(args.out, 'gym.npz'); out = dict(np.load(path)) if os.path.exists(path) else {}; t0 = time.time()
if not ONLY or 'bag' in ONLY:
    # the bag: canvas blown up from the inside, sagging under its own weight, with things in it pushing out
    bag, r0 = soft_box('bag', (0.42, 0.215, 0.21), 0.0068, (*BAG, 0.109)); cloth(bag, float(os.environ.get('PB', 230)), -0.025, float(os.environ.get('TB', 30)), 2.0, float(os.environ.get('MB', 0.10)))
    vg = bag.vertex_groups.new(name='pin'); vg.add([int(i) for i in np.where(r0[:, 2] < -0.1049)[0]], 1.0, 'REPLACE'); bag.modifiers['cloth'].settings.vertex_group_mass = 'pin'        # a stiff board in the bottom
    solid(box('floor', (3, 3, 0.1), (0, 0, -0.05), paper, 0), 0.002)
    for p, r in (((-0.14, -0.05, 0.10), 0.075), ((0.13, -0.035, 0.085), 0.08), ((0.0, 0.03, 0.07), 0.07)):        # shoes and a jumper
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=r); s = bpy.context.object; s.location = (BAG[0] + p[0], BAG[1] + p[1], p[2]); solid(s, 0.004, 5)
    for f in range(1, 60): scene.frame_set(f)
    out['bag_v'], out['bag_f'], out['bag_r'] = result(bag), faces(bag), r0; print('bag', time.time() - t0, out['bag_v'].min(0), out['bag_v'].max(0), flush=True); clear()
if not ONLY or 'towel' in ONLY:
    # the towel: thrown, half folded, over the right end of the bag
    solid(mesh('bag', out['bag_v'].tolist(), out['bag_f'].tolist(), paper), 0.012, 40); solid(box('floor', (3, 3, 0.1), (0, 0, -0.05), paper, 0), 0.004, 40)
    W, L, st = 0.27, 0.50, 0.0075; nx, ny = round(W / st), round(L / st); v, f = [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - 0.5) * W, (j / ny - 0.5) * L; v.append((x * 0.94, y * 0.985, 0.012 * math.sin(x * 30 + 1.2 * math.sin(y * 7)) * min(1, abs(y) * 8)))
            if i and j: q = j * (nx + 1) + i; f.append((q - nx - 2, q - nx - 1, q, q - 1))
    X0, Y0 = BAG[0] + 0.102, BAG[1] - 0.030; T = out['bag_v']; top = float(T[np.hypot(T[:, 0] - X0, T[:, 1] - Y0) < 0.03, 2].max()); HIT = 3
    o = mesh('towel', v, f, paper); o.rotation_euler = (0.05, 0.05, 0.16)
    for g in range(1, HIT + 1): t = (HIT - g) / 24; o.location = (X0 + 0.10 * t, Y0 - 0.10 * t, top + 0.010 + 1.9 * t); o.keyframe_insert('location', frame=g)
    vg = o.vertex_groups.new(name='pin'); vg.add([i for i, c in enumerate(v) if math.hypot(c[0], c[1] * 0.7) < 0.030], 1.0, 'REPLACE')        # a hand's width stays where it lands: bare cloth slides off a round bag
    scene.frame_set(1); cloth(o, 0, 0, 20, 2.5, 0.30, True, 22, 0.006); o.modifiers['cloth'].settings.air_damping = 1.0; o.modifiers['cloth'].settings.vertex_group_mass = 'pin'; fr = []
    for g in range(1, 64): scene.frame_set(g); fr.append(result(o))
    c0 = fr[0].mean(0)                                                      # the fall itself is the towel as it starts, rippling, carried down to that height: the solver bunches it up
    for k in range(1, 11): a = fr[0] + np.array([0.004 * k, -0.005 * k, 1.9 / 24 * k]); a[:, 2] += 0.02 * np.sin((a[:, 1] - c0[1]) * 14 + k * 0.5) * min(1, k / 4) + 0.10 * (a[:, 0] - c0[0]) * min(1, k / 6); fr.insert(0, a)
    out['tow'], out['tow_f'], out['tow_n'] = np.array(fr), faces(o), np.array([nx + 1, ny + 1]); out['tow_r'] = np.array([((i / nx - 0.5) * W, (j / ny - 0.5) * L, 0) for j in range(ny + 1) for i in range(nx + 1)])
    sp = np.abs(np.diff(out['tow'], axis=0)).max((1, 2)); print('towel', time.time() - t0, [round(float(s), 3) for s in sp], [np.round(out['tow'][k].mean(0), 3).tolist() for k in (13, 16, 24, 32, 40, 50, 62)], out['tow'][-1].min(0), out['tow'][-1].max(0), flush=True); clear()
if not ONLY or 'rings' in ONLY:
    # the cereal: the box hits the floor at frame 1 and some of it jumps out of the top
    bpy.ops.rigidbody.world_add(); w = scene.rigidbody_world; w.point_cache.frame_end = 90; w.substeps_per_frame = 30; w.solver_iterations = 30
    def body(o, kind, shape, fr=0.45, re=0.35):
        bpy.context.view_layer.objects.active = o; bpy.ops.rigidbody.object_add(); b = o.rigid_body; b.type, b.collision_shape, b.use_margin, b.collision_margin, b.friction, b.restitution = kind, shape, True, 0.0003, fr, re; return b
    body(box('floor', (4, 4, 0.1), (0, 0, -0.05), paper, 0), 'PASSIVE', 'CONVEX_HULL'); bb = box('box', (0.19, 0.062, 0.272), (*CER, 0.136), paper, 0); body(bb, 'PASSIVE', 'CONVEX_HULL')
    body(mesh('bag', out['bag_v'].tolist(), out['bag_f'].tolist(), paper), 'PASSIVE', 'MESH', 0.8, 0.0)
    for x, y, r, h in ((-0.195, -0.02, 0.066, 0.1), (-0.066, -0.070, 0.045, 0.2)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=(x, y, h / 2)); body(bpy.context.object, 'PASSIVE', 'CYLINDER')
    rn = random.Random(int(os.environ.get('SEED', 6))); rings = []; N = 46
    for k in range(N):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0066, minor_radius=0.0031, major_segments=20, minor_segments=8); o = bpy.context.object; b = body(o, 'ACTIVE', 'CONVEX_HULL', 0.32, 0.38); b.mass, b.linear_damping, b.angular_damping = 0.001, 0.05, 0.12
        x, y, z = CER[0] + rn.uniform(-0.075, 0.075), CER[1] + rn.uniform(-0.018, 0.018), 0.285 + 0.012 * (k % 5); vx, vy, vz = rn.gauss(-0.10, 0.34), rn.gauss(-0.42, 0.30), rn.uniform(0.5, 1.7)
        o.rotation_euler = [rn.uniform(0, 6.28) for _ in range(3)]; o.location = (x, y, z); b.kinematic = True; o.keyframe_insert('location', frame=1); b.keyframe_insert('kinematic', frame=1); o.location = (x + vx / 24, y + vy / 24, z + vz / 24); o.keyframe_insert('location', frame=2); b.kinematic = True; b.keyframe_insert('kinematic', frame=2); b.kinematic = False; b.keyframe_insert('kinematic', frame=3); rings.append(o)
    M = []
    for f in range(1, 80):
        scene.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); M.append([np.array(o.evaluated_get(dg).matrix_world) for o in rings])
    out['rings'] = np.array(M); e = out['rings'][-1][:, :3, 3]; sp = np.abs(np.diff(out['rings'][:, :, :3, 3], axis=0)).max((1, 2)); print('rings', time.time() - t0, 'moving until', int(np.where(sp > 0.0006)[0].max()), '\n', np.round(e[np.abs(e[:, 0]) < 0.3], 2).tolist(), flush=True); clear()
np.savez_compressed(path, **out); sys.stdout.flush(); os._exit(0)
