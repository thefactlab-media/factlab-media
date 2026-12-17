"""3D map swoop to the Gimli airfield (adapted from tools/map/map3d.py). The OpenStreetMap ground is painted as an image;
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
lat0, lon0 = D['center']
HERO = ((-87.6315 - lon0) * math.cos(math.radians(lat0)) * 111320, (41.88562 - lat0) * 110540, 0)
from shapely.geometry import Polygon as _P, box as _box
_hb = _box(HERO[0]-52, HERO[1]-14, HERO[0]+52, HERO[1]+14)
for b in D['buildings']: b['h'] = 9 + (int(b['id']) % 5) * 2.5
D['buildings'] = [b for b in D['buildings'] if len(b['pts'])>2 and _P(b['pts']).buffer(0).distance(_hb) > 3]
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
    try: f = bm.faces.new([bm.verts.new((x, y, 0.2)) for x, y in pts])
    except ValueError: continue
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z += bd['h']
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
o = bpy.data.objects.new('bld', me); sc.collection.objects.link(o); o.data.materials.append(M['bld'])
# ---- the Lake Street block: a 320 ft (97 m) row of shops, stylised in brand orange ----
PT = Vector(HERO)
hero = bpy.data.objects.new('hero', None); sc.collection.objects.link(hero); hero.location = PT
def blk(loc, size, key='pin2'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); b = bpy.context.object; b.scale = size; b.parent = hero; b.data.materials.append(M[key]); return b
for k in range(5):
    blk((-39 + k * 19.5, 0, 13 + (k % 2) * 1.5), (18.2, 22, 26 + (k % 2) * 3))
HT_ = 29
bpy.ops.mesh.primitive_cone_add(radius1=0, radius2=9, depth=26, location=(0, 0, 0)); pin = bpy.context.object; pin.data.materials.append(M['pin'])
bpy.ops.mesh.primitive_uv_sphere_add(radius=11, location=(0, 0, 15)); ball = bpy.context.object; ball.parent = pin; ball.data.materials.append(M['pin'])
for f, z in ((1, 800), (60, 800), (74, HT_ + 30), (80, HT_ + 44), (86, HT_ + 30), (FR, HT_ + 32)):
    pin.location = (PT.x, PT.y, z); pin.keyframe_insert('location', frame=f)
# camera: high from the south over the confluence -> swoop low from downstream (southwest) to the bridge
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 26; cam.data.clip_end = 40000
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
for f, loc, t in ((1, (PT.x + 160, PT.y - 760, 760), (PT.x, PT.y + 10, 10)), (80, (PT.x - 50, PT.y - 320, 190), (PT.x, PT.y, 14)),
                  (FR, (PT.x - 80, PT.y - 190, 85), (PT.x + 4, PT.y, 14))):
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
    p = world_to_camera_view(sc, cam, pin.matrix_world.translation + Vector((0, 0, 40)))
    pos[f] = (p.x, 1 - p.y)
    path = f'{OUT}/f{f:04d}.png'
    if not os.path.exists(path): sc.render.filepath = path; bpy.ops.render.render(write_still=True)
pj = f'{OUT}/pin.json'; old = json.load(open(pj)) if os.path.exists(pj) else {}
old.update({str(k): v for k, v in pos.items()}); json.dump(old, open(pj, 'w')); print('done', start, end)
