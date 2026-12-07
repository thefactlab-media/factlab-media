"""Shot 'pipes': cutaway of one Hoover Dam column revealing the 1-inch cooling coils, then chilled water, then grout.
Frames 1-166 = reveal (line 'steel pipe'), 167-370 = water + cooling + grout. Usage: python3 pipes.py START END"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from common import *
start, end = int(sys.argv[-2]), int(sys.argv[-1])
FR = 370
sc = setup(samples=10, frames=FR)
world_hdri(sc, strength=0.75, rot=2.4)
sun(3.6, (38, 0, -140))
CON = pbr('concrete', 'concrete_wall_004', scale=0.18, tint=(1.45, 1.42, 1.45), bump=0.5)
ROCK = pbr('rock', 'cliff_side', scale=0.08, tint=(0.9, 0.65, 0.5), bump=0.8)
# heat tint on the concrete: mix base colour toward glowing orange, keyed
nt = CON.node_tree; b = nt.nodes['Principled BSDF']
src = b.inputs['Base Color'].links[0].from_socket
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
nt.links.new(src, mx.inputs[6]); mx.inputs[7].default_value = (1.0, 0.36, 0.12, 1); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
b.inputs['Emission Color'].default_value = (1.0, 0.32, 0.08, 1)
heat = mx.inputs['Factor']
for f, v, e in ((1, 0.3, 0.35), (170, 0.3, 0.35), (300, 0.0, 0.0), (FR, 0.0, 0.0)):
    heat.default_value = v; heat.keyframe_insert('default_value', frame=f)
    b.inputs['Emission Strength'].default_value = e; b.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
# pipe material: polished steel -> blue water dashes -> matte grey grout
PIPE = bpy.data.materials.new('pipe'); PIPE.use_nodes = True; pn = PIPE.node_tree.nodes; pl = PIPE.node_tree.links.new
pb = pn['Principled BSDF']; pb.inputs['Metallic'].default_value = 1.0; pb.inputs['Roughness'].default_value = 0.28
pb.inputs['Base Color'].default_value = (0.82, 0.83, 0.86, 1)
tc = pn.new('ShaderNodeTexCoord'); mp = pn.new('ShaderNodeMapping'); wv = pn.new('ShaderNodeTexWave')
wv.wave_type = 'BANDS'; wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 1.2; wv.inputs['Distortion'].default_value = 0
pl(tc.outputs['Object'], mp.inputs['Vector']); pl(mp.outputs['Vector'], wv.inputs['Vector'])
cr = pn.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = 0.55; cr.color_ramp.elements[0].color = (0, 0, 0, 1)
cr.color_ramp.elements[1].position = 0.75; cr.color_ramp.elements[1].color = (1, 1, 1, 1)
pl(wv.outputs['Fac'], cr.inputs['Fac'])
em = pn.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; pl(cr.outputs['Color'], em.inputs[0])
pl(em.outputs[0], pb.inputs['Emission Strength']); pb.inputs['Emission Color'].default_value = (0.02, 0.35, 1.0, 1)
for f, v in ((1, 0), (172, 0), (196, 2.2), (300, 2.2), (330, 0.0), (FR, 0)):
    em.inputs[1].default_value = v; em.inputs[1].keyframe_insert('default_value', frame=f)
for f, ph in ((1, 0), (FR, -60)):
    wv.inputs['Phase Offset'].default_value = ph; wv.inputs['Phase Offset'].keyframe_insert('default_value', frame=f)
for f, met, ro, col in ((1, 1.0, 0.28, (0.82, 0.83, 0.86)), (172, 1.0, 0.28, (0.82, 0.83, 0.86)), (196, 0.5, 0.3, (0.2, 0.45, 0.95)), (300, 0.5, 0.3, (0.2, 0.45, 0.95)), (340, 0.0, 0.85, (0.55, 0.55, 0.53)), (FR, 0.0, 0.85, (0.55, 0.55, 0.53))):
    pb.inputs['Metallic'].default_value = met; pb.inputs['Metallic'].keyframe_insert('default_value', frame=f)
    pb.inputs['Roughness'].default_value = ro; pb.inputs['Roughness'].keyframe_insert('default_value', frame=f)
    pb.inputs['Base Color'].default_value = (*col, 1); pb.inputs['Base Color'].keyframe_insert('default_value', frame=f)
# ground
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0)); g = bpy.context.object; g.data.materials.append(ROCK)
# the column: 4 lifts, 6 x 6 x 1 each, with small gaps for lift lines
W, LH, N = 6.0, 1.0, 4
lifts = []
for k in range(N):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, k * LH + LH / 2)); c = bpy.context.object
    c.scale = (W, W, LH - 0.025); c.data.materials.append(CON); bevel(c, 0.03); lifts.append(c)
# cutter: carves away the front quarter (x>0, y<0) as it slides in
bpy.ops.mesh.primitive_cube_add(size=1); cut = bpy.context.object; cut.display_type = 'WIRE'; cut.hide_render = True
cut.scale = (3.2, 3.2, 6)
for f, loc in ((1, (5.0, -5.0, 2.5)), (14, (5.0, -5.0, 2.5)), (60, (1.55, -1.55, 2.5)), (FR, (1.55, -1.55, 2.5))):
    cut.location = loc; cut.keyframe_insert('location', frame=f)
for c in lifts:
    bo = c.modifiers.new('cut', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
    c.modifiers.move(len(c.modifiers) - 1, 0)
# cooling coils: a serpentine of 1-inch pipe on top of each lift (drawn larger than scale)
def coil(z, runs=8, margin=0.35):
    cu = bpy.data.curves.new('coil', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.05; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); pts = []
    x0, x1 = -W / 2 + margin, W / 2 - margin; step = (W - 2 * margin) / (runs - 1)
    for r in range(runs):
        y = -W / 2 + margin + r * step
        a, bb = (x0 + step / 2, x1 - step / 2) if True else (x0, x1)
        xs = (a, bb) if r % 2 == 0 else (bb, a)
        # straight run then a half-circle bend to the next run
        pts.append((xs[0], y)); pts.append((xs[1], y))
        if r < runs - 1:
            cx = xs[1]; sgn = 1 if r % 2 == 0 else -1
            for q in range(1, 8):
                ang = -math.pi / 2 + q * math.pi / 8
                pts.append((cx + sgn * math.cos(ang) * step / 2, y + step / 2 + math.sin(ang) * step / 2))
    sp.points.add(len(pts) - 1)
    for p, (x, y) in zip(sp.points, pts): p.co = (x, y, z, 1)
    o = bpy.data.objects.new('coil', cu); sc.collection.objects.link(o); o.data.materials.append(PIPE); return o
coils = [coil(k * LH + 0.5) for k in range(N)]
# riser pipe at the cut corner linking the layers
bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=N * LH + 0.6, location=(W / 2 - 0.35 - 0.0, -W / 2 + 0.35, (N * LH) / 2 + 0.3))
rs = bpy.context.object; rs.data.materials.append(PIPE); rs.location = (-W / 2 + 0.35, W / 2 - 0.35, rs.location.z)
# camera: front-right, pushes in as the cut opens, then orbits low along the coils
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 22; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4.0
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt); cam.data.dof.focus_object = tgt
keys = ((1, (8.2, -10.2, 6.2), (0.4, -0.4, 2.1)), (166, (5.6, -6.6, 4.3), (0.9, -0.9, 2.0)),
        (260, (6.4, -3.4, 2.9), (1.0, -1.0, 1.9)), (FR, (3.4, -6.3, 3.4), (0.9, -0.9, 1.9)))
for f, loc, t in keys:
    cam.location = loc; cam.keyframe_insert('location', frame=f); tgt.location = t; tgt.keyframe_insert('location', frame=f)
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
render_range(sc, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pipes'), start, end)
print('done', start, end)
