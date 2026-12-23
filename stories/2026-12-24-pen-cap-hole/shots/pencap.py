# Blender shot: translucent pen cap on a desk, camera pushes in on the air hole. usage: python3 pencap.py START END
import bpy, bmesh, math, sys, os
from mathutils import Vector
A, B = int(sys.argv[1]), int(sys.argv[2]); N = 192
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pencap')
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12
sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = 50
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = N
sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = -0.2
# world: soft warm studio sky
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.92, 0.88, 0.8, 1); bg.inputs[1].default_value = 0.9
# desk: cream paper with fine bump
bpy.ops.mesh.primitive_plane_add(size=80); desk = bpy.context.object
m = bpy.data.materials.new('paper'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
p.inputs['Base Color'].default_value = (0.93, 0.89, 0.78, 1); p.inputs['Roughness'].default_value = 0.85
nt = m.node_tree; tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 300; tex.inputs['Detail'].default_value = 6
bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.08
nt.links.new(tex.outputs['Fac'], bump.inputs['Height']); nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
desk.data.materials.append(m)
# cap: revolve a closed profile around X axis
prof = [(0, .66), (2.55, .66), (2.78, .6), (2.93, .48), (3.0, .32), (3.0, .15), (2.86, .15), (2.86, .27), (2.72, .42), (2.5, .52), (0, .52)]
bm = bmesh.new()
vs = [bm.verts.new((x, r, 0)) for x, r in prof]
es = [bm.edges.new((vs[i], vs[(i + 1) % len(vs)])) for i in range(len(vs))]
bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(1, 0, 0), angle=math.tau, steps=64, use_merge=True)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
me = bpy.data.meshes.new('cap'); bm.to_mesh(me); bm.free()
cap = bpy.data.objects.new('cap', me); sc.collection.objects.link(cap)
for f in me.polygons: f.use_smooth = True
bv = cap.modifiers.new('bv', 'BEVEL'); bv.width = 0.015; bv.segments = 2
cap.location = (0, 0, .66); cap.rotation_euler = (0, 0, math.radians(20))
cm = bpy.data.materials.new('plastic'); cm.use_nodes = True; q = cm.node_tree.nodes['Principled BSDF']
q.inputs['Base Color'].default_value = (0.05, 0.22, 0.75, 1); q.inputs['Roughness'].default_value = 0.12
for n in ('Transmission Weight', 'Transmission'):
    if n in q.inputs: q.inputs[n].default_value = 0.45; break
q.inputs['IOR'].default_value = 1.45
cap.data.materials.append(cm)
# lights
bpy.ops.object.light_add(type='AREA', location=(4, -6, 8)); k = bpy.context.object; k.data.energy = 900; k.data.size = 7; k.rotation_euler = (math.radians(35), 0, math.radians(30))
bpy.ops.object.light_add(type='AREA', location=(-5, 5, 3)); r = bpy.context.object; r.data.energy = 300; r.data.size = 4; r.data.color = (1, .8, .6)
r.rotation_euler = (math.radians(70), 0, math.radians(-135))
# camera
cam = bpy.data.cameras.new('c'); cam.lens = 38; cam.dof.use_dof = True; cam.dof.aperture_fstop = 3.2
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
tipw = cap.matrix_world @ Vector((3.0, 0, 0))
tgt = bpy.data.objects.new('t', None); sc.collection.objects.link(tgt); tgt.location = tipw
tc = co.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
cam.dof.focus_object = tgt
def ease(x): return x * x * (3 - 2 * x)
for f in range(A, B + 1):
    u = ease((f - 1) / (N - 1))
    d = 6.5 - 4.0 * u                      # distance from tip
    ang = math.radians(20 - 18 * u)       # swing slightly
    h = 1.9 - 1.15 * u
    co.location = (tipw.x + d * math.cos(ang), tipw.y + d * math.sin(ang), h)
    sc.frame_set(f); sc.render.filepath = os.path.join(OUT, 'f%04d.png' % f)
    if os.path.exists(sc.render.filepath): continue
    bpy.ops.render.render(write_still=True)
