# The picture on the C3 snack card: cinnamon tortilla crisps with honey yogurt. Modelled and photographed here (F-036).
#   python c3_food.py <out folder> --frames 0 --w 1000 --samples 200
from c3_crisps import *
scene.render.resolution_y = round(args.w * 0.86)

wood = mat('walnut', (0.12, 0.06, 0.03), 0.42); n, l = wood.node_tree.nodes, wood.node_tree.links
mp, tx = n.new('ShaderNodeMapping'), n.new('ShaderNodeTexNoise'); mp.inputs['Scale'].default_value = (3.5, 46, 1); mp.inputs['Rotation'].default_value = (0, 0, 0.12); tx.inputs['Scale'].default_value = 4; tx.inputs['Detail'].default_value = 9; tx.inputs['Distortion'].default_value = 0.6
l.new(n.new('ShaderNodeTexCoord').outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs[0], tx.inputs['Vector']); ramp_by(wood, tx.outputs[0], [(0.30, (0.030, 0.014, 0.007)), (0.52, (0.082, 0.038, 0.018)), (0.72, (0.135, 0.068, 0.033))])
b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = 0.25, 0.0006; l.new(tx.outputs[0], b.inputs['Height']); l.new(b.outputs[0], n['Principled BSDF'].inputs['Normal'])
box('table', (1.8, 1.8, 0.02), (0, 0, -0.0102), wood, 0)

glaze = speckled(smudged(mat('blue glaze', (0.035, 0.075, 0.10), 0.2, **{'Coat Weight': 0.5, 'Coat Roughness': 0.06}), 0.14, 0.34, 20), (0.040, 0.085, 0.110), (0.008, 0.016, 0.022), 240, 0.33)
plate = lathe('plate', [(0, 0.003), (0.085, 0.003), (0.096, 0.007), (0.128, 0.024), (0.1315, 0.0262), (0.1325, 0.0280), (0.1300, 0.0290), (0.126, 0.0278), (0.094, 0.0118), (0.084, 0.0085), (0, 0.008)], glaze, None, 192)
DX, DY = 0.036, 0.040                                                        # the dip sits on the plate, up and to the right
dip = lathe('dip bowl', DIP, ceramic, None, 160); dip.location = (DX, DY, 0.0086); bpy.context.view_layer.update()

def make():
    out = []
    for i in range(34):
        o = crisp(i + 11); a = random.uniform(2.3, 6.9); rr = random.uniform(0.045, 0.090)          # round the dip, thickest at the front left
        o.location = (rr * math.cos(a) - 0.012, rr * math.sin(a) - 0.010, 0.050 + 0.0075 * i); o.rotation_euler = (random.uniform(-0.7, 0.7), random.uniform(-0.7, 0.7), random.uniform(0, 6.28)); out.append(o)
    return out
wall = lathe('catch', [(0.128, 0.026), (0.150, 0.09), (0.16, 0.5)], ceramic, None, 64)
guard = lathe('guard', [(0.0480, 0.040), (0.0480, 0.5), (0, 0.5)], ceramic, None, 48); guard.location = dip.location; bpy.context.view_layer.update()
loose = drop(make, [plate, dip, wall, guard])
for o in (wall, guard): bpy.data.objects.remove(o)
for o in loose:
    if o.matrix_world.translation.z < -0.01 or math.hypot(*o.matrix_world.translation.xy) > 0.17 or math.hypot(o.matrix_world.translation.x - DX, o.matrix_world.translation.y - DY) < 0.046: o.hide_render = True

yogurt_dip((DX, DY, 0.0086))
# crumbs on the plate and the table
for _ in range(90):
    t_, r_ = random.uniform(2.5, 6.6), random.uniform(0.10, 0.20); on = r_ < 0.128; speck(r_ * math.cos(t_), r_ * math.sin(t_), (0.010 + max(0, r_ - 0.094) * 0.5) if on else 0.0006, random.uniform(0.0003, 0.0013), crisp_m if random.random() < 0.6 else cin)

area((-0.55, 0.40, 0.46), (0, 0, 0), 20, 0.20, (1, 0.86, 0.68)); area((0.7, -0.3, 0.6), (0, 0, 0), 2.6, 0.9, (0.85, 0.92, 1)); area((0.1, 0.8, 0.35), (0, 0, 0.03), 4, 0.5, (1, 0.90, 0.78)); world((0.7, 0.75, 0.85), 0.16)
tgt = (0.004, 0.004, 0.030); cam = camera(85); cam.location = (0.02, -0.46, 0.43); look(cam, tgt); cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 24; cam.data.lens = 66
cam.data.dof.use_dof, cam.data.dof.aperture_fstop, cam.data.dof.focus_distance = True, 4.0, (cam.location - Vector(tgt)).length - 0.01
scene.view_settings.exposure = 0.22
run(lambda f: None)
