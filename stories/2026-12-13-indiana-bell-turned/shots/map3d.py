"""3D map swoop to the Indiana Bell site, Indianapolis (adapted from tools/map/map3d.py). The OpenStreetMap ground is painted as an image;
placed from the WV end at the 6th Street memorial. Usage: python3 map3d.py START END"""
import bpy, bmesh, json, math, sys, os
import numpy as np
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); MD = os.path.join(HERE, 'map')
start, end = int(sys.argv[-2]), int(sys.argv[-1])
D = json.load(open(f'{MD}/scene.json')); OUT = os.path.join(HERE, 'mapshot'); os.makedirs(OUT, exist_ok=True)
FR = 120
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 50
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 10; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3
sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = FR
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.92, 0.9, 0.84, 1); world.node_tree.nodes['Background'].inputs[1].default_value = 0.55
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.0; sun.data.angle = math.radians(3); sun.data.color = (1, .9, .75); sun.rotation_euler = (math.radians(48), 0, math.radians(-40))
def mat(name, hexs, rough=0.85, metal=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    rgb = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    b.inputs['Base Color'].default_value = (*[c ** 2.2 for c in rgb], 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
M = {'bld': mat('bld', '#C9BC9B'), 'silver': mat('silver', '#D7DDE4', 0.35, 0.8), 'deck': mat('deck', '#9AA3AE', 0.6, 0.3), 'pin': mat('pin', '#E5533D', 0.5), 'pin2': mat('pin2', '#FF6A1A', 0.55),
     'land': mat('land', '#E9DFC5')}
x0, y0, x1, y1 = D['frame']
bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, -0.4)); lp = bpy.context.object; lp.scale = ((x1 - x0) * 8, (y1 - y0) * 8, 1); lp.data.materials.append(M['land'])
bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 0)); gp = bpy.context.object; gp.scale = (x1 - x0, y1 - y0, 1)
gm = bpy.data.materials.new('ground'); gm.use_nodes = True; nn = gm.node_tree.nodes
it = nn.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{MD}/ground.png'); it.interpolation = 'Cubic'
nn['Principled BSDF'].inputs['Roughness'].default_value = 0.9
gm.node_tree.links.new(it.outputs['Color'], nn['Principled BSDF'].inputs['Base Color']); gp.data.materials.append(gm)
me = bpy.data.meshes.new('bld'); bm = bmesh.new()
for bd in D['buildings']:
    pts = bd['pts']
    if len(pts) < 3: continue
    if abs(sum(p[0] for p in pts)/len(pts) - ((-86.15843 - D['center'][1]) * math.cos(math.radians(D['center'][0])) * 111320)) < 55 and abs(sum(p[1] for p in pts)/len(pts) - (39.77093 - D['center'][0]) * 110540) < 45: continue
    try: f = bm.faces.new([bm.verts.new((x, y, 0.2)) for x, y in pts])
    except ValueError: continue
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z += bd['h']
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
o = bpy.data.objects.new('bld', me); sc.collection.objects.link(o); o.data.materials.append(M['bld'])
# ---- the Indiana Bell site (stylised art-deco block in brand orange) at Meridian and New York Streets ----
lat0, lon0 = D['center']; kx, ky = math.cos(math.radians(lat0)) * 111320, 110540
PT = Vector(((-86.15843 - lon0) * kx, (39.77093 - lat0) * ky, 0))
hero = bpy.data.objects.new('hero', None); sc.collection.objects.link(hero); hero.location = PT; hero.rotation_euler = (0, 0, 0)
def blk(loc, size):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); b = bpy.context.object; b.scale = size; b.parent = hero; b.data.materials.append(M['pin2']); return b
blk((0, 0, 14), (52, 36, 28)); blk((0, 0, 34), (38, 26, 12)); blk((0, 0, 44), (24, 16, 8))
HT_ = 52
bpy.ops.mesh.primitive_cone_add(radius1=0, radius2=20, depth=55, location=(0, 0, 0)); pin = bpy.context.object; pin.data.materials.append(M['pin'])
bpy.ops.mesh.primitive_uv_sphere_add(radius=23, location=(0, 0, 30)); ball = bpy.context.object; ball.parent = pin; ball.data.materials.append(M['pin'])
for f, z in ((1, 1200), (60, 1200), (74, HT_ + 48), (80, HT_ + 78), (86, HT_ + 48), (FR, HT_ + 50)):
    pin.location = (PT.x, PT.y, z); pin.keyframe_insert('location', frame=f)
# camera: high from the south over the confluence -> swoop low from downstream (southwest) to the bridge
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 26; cam.data.clip_end = 40000
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
for f, loc, t in ((1, (PT.x + 300, PT.y - 1700, 1500), (PT.x, PT.y + 150, 0)), (80, (PT.x - 120, PT.y - 800, 520), (PT.x, PT.y, 30)),
                  (FR, (PT.x - 330, PT.y - 330, 150), (PT.x + 10, PT.y + 10, 30))):
    cam.location = loc; cam.keyframe_insert('location', frame=f); tgt.location = t; tgt.keyframe_insert('location', frame=f)
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
for ob in (cam, tgt, pin):
    ad = ob.animation_data
    if ad and ad.action and hasattr(ad.action, 'fcurves'):
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.easing = 'EASE_IN_OUT'
pos = {}
for f in range(start, end + 1):
    sc.frame_set(f)
    p = world_to_camera_view(sc, cam, pin.matrix_world.translation + Vector((0, 0, 70)))
    pos[f] = (p.x, 1 - p.y)
    path = f'{OUT}/f{f:04d}.png'
    if not os.path.exists(path): sc.render.filepath = path; bpy.ops.render.render(write_still=True)
pj = f'{OUT}/pin.json'; old = json.load(open(pj)) if os.path.exists(pj) else {}
old.update({str(k): v for k, v in pos.items()}); json.dump(old, open(pj, 'w')); print('done', start, end)
