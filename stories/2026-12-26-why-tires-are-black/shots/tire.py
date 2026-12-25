# Blender shot: a cream rubber tire; black spreads across it like soot. usage: python3 tire.py START END
import bpy, bmesh, math, sys, os
from mathutils import Vector
A, B = int(sys.argv[1]), int(sys.argv[2]); N = 200
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'tire')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = 50
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = N
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = -0.1
# sky (Poly Haven kloofendal_43d_clear_puresky, CC0)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; bg = nt.nodes['Background']; env = nt.nodes.new('ShaderNodeTexEnvironment')
env.image = bpy.data.images.load(os.path.join(HERE, 'sky.hdr')); nt.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs[1].default_value = 1.0
# ground: Poly Haven concrete_floor_02 (CC0)
bpy.ops.mesh.primitive_plane_add(size=60); g = bpy.context.object
m = bpy.data.materials.new('conc'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (14, 14, 14)
d = nt.nodes.new('ShaderNodeTexImage'); d.image = bpy.data.images.load(os.path.join(HERE, 'conc_diff.jpg'))
r = nt.nodes.new('ShaderNodeTexImage'); r.image = bpy.data.images.load(os.path.join(HERE, 'conc_rough.jpg')); r.image.colorspace_settings.name = 'Non-Color'
nt.links.new(tc.outputs['UV'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], d.inputs['Vector']); nt.links.new(mp.outputs['Vector'], r.inputs['Vector'])
nt.links.new(d.outputs['Color'], p.inputs['Base Color']); nt.links.new(r.outputs['Color'], p.inputs['Roughness'])
g.data.materials.append(m)
# tire: revolve a rounded profile around the Y axis, wheel stands on the ground
prof = [(.60, -.27), (.80, -.35), (.95, -.31), (1.0, -.22), (1.0, .22), (.95, .31), (.80, .35), (.60, .27)]
bm = bmesh.new(); vs = [bm.verts.new((x, y, 0)) for x, y in prof]
es = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 1, 0), angle=math.tau, steps=96, use_merge=True)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
me = bpy.data.meshes.new('tire'); bm.to_mesh(me); bm.free()
tire = bpy.data.objects.new('tire', me); sc.collection.objects.link(tire)
for f in me.polygons: f.use_smooth = True
sd = tire.modifiers.new('sd', 'SUBSURF'); sd.levels = 1; sd.render_levels = 1
tire.location = (0, 0, 1.0); tire.rotation_euler = (0, 0, 0)
tm = bpy.data.materials.new('rubber'); tm.use_nodes = True; nt = tm.node_tree; p = nt.nodes['Principled BSDF']
p.inputs['Roughness'].default_value = 0.78
co = nt.nodes.new('ShaderNodeTexCoord')
# soot spreading: noise + animated offset -> sharp-ish mask
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.0; nz.inputs['Detail'].default_value = 8; nt.links.new(co.outputs['Object'], nz.inputs['Vector'])
# sweep along the wheel's height so the black rises from the ground up
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(co.outputs['Object'], sep.inputs['Vector'])
add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; nt.links.new(nz.outputs['Fac'], add.inputs[0])
mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 0.45; nt.links.new(sep.outputs['Z'], mul.inputs[0])
sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; nt.links.new(add.outputs[0], sub.inputs[0]); nt.links.new(mul.outputs[0], sub.inputs[1])
off = nt.nodes.new('ShaderNodeValue'); nt.links.new(off.outputs[0], add.inputs[1])
mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.46; mr.inputs['From Max'].default_value = 0.56; nt.links.new(sub.outputs[0], mr.inputs['Value'])
mix = nt.nodes.new('ShaderNodeMixRGB'); mix.inputs['Color1'].default_value = (0.74, 0.66, 0.50, 1); mix.inputs['Color2'].default_value = (0.012, 0.012, 0.014, 1)
nt.links.new(mr.outputs['Result'], mix.inputs['Fac']); nt.links.new(mix.outputs['Color'], p.inputs['Base Color'])
# tread rings bump (wave bands along the axis) + fine rubber grain
wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'; wv.bands_direction = 'Y'; wv.inputs['Scale'].default_value = 7; wv.inputs['Distortion'].default_value = 0.3
nt.links.new(co.outputs['Object'], wv.inputs['Vector'])
bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.5; bmp.inputs['Distance'].default_value = 0.02
nt.links.new(wv.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs['Normal'], p.inputs['Normal'])
tire.data.materials.append(tm)
# wheel rim: steel disc and hub
def steel():
    sm = bpy.data.materials.new('steel'); sm.use_nodes = True; q = sm.node_tree.nodes['Principled BSDF']
    q.inputs['Base Color'].default_value = (.62, .64, .67, 1); q.inputs['Metallic'].default_value = 1; q.inputs['Roughness'].default_value = .32; return sm
sm = steel()
bpy.ops.mesh.primitive_cylinder_add(radius=.62, depth=.5, location=(0, 0, 1.0), rotation=(math.pi / 2, 0, 0), vertices=64)
rim = bpy.context.object; rim.data.materials.append(sm)
bpy.ops.mesh.primitive_cylinder_add(radius=.2, depth=.62, location=(0, 0, 1.0), rotation=(math.pi / 2, 0, 0), vertices=48)
hub = bpy.context.object; hub.data.materials.append(sm)
for k in range(5):
    a = k / 5 * math.tau
    bpy.ops.mesh.primitive_cylinder_add(radius=.045, depth=.66, location=(math.cos(a) * .36, 0, 1.0 + math.sin(a) * .36), rotation=(math.pi / 2, 0, 0), vertices=24)
    bpy.context.object.data.materials.append(sm)
for o in (rim, hub):
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = .01; bv.segments = 2
# sun
bpy.ops.object.light_add(type='SUN', location=(4, -5, 8)); s = bpy.context.object; s.data.energy = 2.6; s.rotation_euler = (math.radians(50), 0, math.radians(35))
# camera: low, orbiting from 3/4 front toward the side, slow push in
cam = bpy.data.cameras.new('c'); cam.lens = 24; cam.dof.use_dof = True; cam.dof.aperture_fstop = 5.6
cobj = bpy.data.objects.new('c', cam); sc.collection.objects.link(cobj); sc.camera = cobj
tgt = bpy.data.objects.new('t', None); sc.collection.objects.link(tgt); tgt.location = (0, 0, 1.0)
t_ = cobj.constraints.new('TRACK_TO'); t_.target = tgt; t_.track_axis = 'TRACK_NEGATIVE_Z'; t_.up_axis = 'UP_Y'; cam.dof.focus_object = tgt
def ease(x): return x * x * (3 - 2 * x)
for f in range(A, B + 1):
    u = (f - 1) / (N - 1)
    off.outputs[0].default_value = -0.75 + 1.45 * ease(min(1, max(0, (u - .10) / .72)))   # soot sweeps in from 12% to 78% of the shot
    ang = math.radians(-62 + 42 * ease(u))      # from the side-front toward the front-right
    d = 5.2 - 1.3 * ease(u); h = 0.55 + 0.5 * ease(u)
    cobj.location = (d * math.sin(ang), -d * math.cos(ang), h)
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, 'f%04d.png' % f)
    if os.path.exists(sc.render.filepath): continue
    bpy.ops.render.render(write_still=True)
