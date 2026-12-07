"""3D map swoop of Hoover Dam / Black Canyon from OpenStreetMap shapes (adapted from tools/map/map3d.py).
Stylised relief: canyon plateau, Lake Mead level, river level, the dam in brand orange. Usage: python3 map3d.py START END"""
import bpy, bmesh, json, math, sys, os
import numpy as np, mapbox_earcut as ec
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from shapely.geometry import LineString, Polygon, box as sbox
HERE = os.path.dirname(os.path.abspath(__file__)); MD = os.path.join(HERE, 'map')
start, end = int(sys.argv[-2]), int(sys.argv[-1])
D = json.load(open(f'{MD}/scene.json')); OUT = os.path.join(HERE, 'mapshot'); os.makedirs(OUT, exist_ok=True)
FR = 184
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 50
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2
sc.view_settings.view_transform = 'Standard'; sc.render.film_transparent = True
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = FR
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.95, 0.88, 0.78, 1); world.node_tree.nodes['Background'].inputs[1].default_value = 0.6
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.4; sun.data.angle = math.radians(3); sun.data.color = (1, .9, .78); sun.rotation_euler = (math.radians(50), 0, math.radians(-120))
def mat(name, hexs, rough=0.85):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    rgb = [int(hexs[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    b.inputs['Base Color'].default_value = (*[c ** 2.2 for c in rgb], 1); b.inputs['Roughness'].default_value = rough; return m
M = {'cliff': mat('cliff', '#B5552E'), 'water': mat('water', '#1F5C63', 0.25), 'river': mat('river', '#2A6E73', 0.3), 'dam': mat('dam', '#FF6A1A', 0.6),
     'deck': mat('deck', '#F4EBD8'), 'pin': mat('pin', '#E8402A'), 'bed': mat('bed', '#8E3F22')}
# plateau top uses the painted ground image, mapped by world XY over the frame
x0, y0, x1, y1 = D['frame']
top = bpy.data.materials.new('top'); top.use_nodes = True; nn = top.node_tree.nodes; L = top.node_tree.links.new
tc = nn.new('ShaderNodeTexCoord'); mp = nn.new('ShaderNodeMapping'); mp.vector_type = 'POINT'
mp.inputs['Location'].default_value = (-x0 / (x1 - x0), -y0 / (y1 - y0), 0); mp.inputs['Scale'].default_value = (1 / (x1 - x0), 1 / (y1 - y0), 1)
it = nn.new('ShaderNodeTexImage'); it.image = bpy.data.images.load(f'{MD}/ground.png'); it.extension = 'EXTEND'
L(tc.outputs['Object'], mp.inputs['Vector']); L(mp.outputs['Vector'], it.inputs['Vector']); L(it.outputs['Color'], nn['Principled BSDF'].inputs['Base Color'])
nn['Principled BSDF'].inputs['Roughness'].default_value = 0.9
RIM, LAKE, CREST = 240.0, 125.0, 180.0
def prism(name, pts, z0, z1, mside, mtop, bot=False):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    a = np.array(pts, dtype=np.float64); tri = ec.triangulate_float64(a, np.array([len(pts)], dtype=np.uint32))
    vt = [bm.verts.new((x, y, z1)) for x, y in pts]; vb = [bm.verts.new((x, y, z0)) for x, y in pts]
    for i in range(0, len(tri), 3):
        try: f = bm.faces.new([vt[tri[i]], vt[tri[i + 1]], vt[tri[i + 2]]]); f.material_index = 1
        except ValueError: pass
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        try: f = bm.faces.new([vb[i], vb[j], vt[j], vt[i]]); f.material_index = 0
        except ValueError: pass
    bm.normal_update()
    for f in bm.faces:
        if f.material_index == 1 and f.normal.z < 0: f.normal_flip()
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index == 0])
    bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    o.data.materials.append(mside); o.data.materials.append(mtop); return o
pieces = D['pieces']; areas = [abs(Polygon(p).area) for p in pieces]
land_i = int(np.argmax(areas))
# carve the canyon between the dam and the river piece (OSM leaves a gap there), and drop the modern bridges (1933 story)
from shapely.geometry import Point
from shapely.ops import unary_union as _uu
_dam = Polygon(D['dam'][0]['pts']); _dc = _dam.centroid
_riv = [Polygon(p) for i, p in enumerate(pieces) if i != land_i and Polygon(p).representative_point().y < _dc.y]
from shapely.ops import nearest_points
from shapely.geometry import LineString as _LS
_rv = _uu(_riv); _p1, _p2 = nearest_points(_dam, _rv)
_near = _uu([_LS([(_dc.x, _dc.y), (_p2.x, _p2.y)]).buffer(75), _dam.buffer(6)])
_land = Polygon(pieces[land_i]).buffer(0).difference(_near)
for _k, _g in enumerate(getattr(_land, 'geoms', None) or [_land]):
    if _g.area > 20000: prism(f'land{_k}', list(_g.exterior.coords)[:-1], 0, RIM, M['cliff'], top)

# canyon floor + water: lake pieces at LAKE level, river piece (below the dam, south) at river level
dam_pts = D['dam'][0]['pts']; dcy = sum(p[1] for p in dam_pts) / len(dam_pts)
bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, -2)); bed = bpy.context.object; bed.scale = (x1 - x0, y1 - y0, 1); bed.data.materials.append(M['bed'])
for i, p in enumerate(pieces):
    if i == land_i: continue
    cy = Polygon(p).representative_point().y
    z = LAKE if cy > dcy else 6.0
    prism(f'water{i}', p, -2, z, M['bed'], M['water'] if z > 10 else M['river'])
# the dam (orange) from the river up to the crest, plus bridges at deck height
dam = prism('dam', dam_pts, 0, CREST, M['dam'], M['dam'])
FRAME = sbox(x0, y0, x1, y1)
for r in D['roads']:
    continue
    g = LineString(r['pts']).intersection(FRAME)
    if g.is_empty: continue
    g = g.buffer(r['w'] / 2 + 2, cap_style=2, join_style=2)
    for gg in (getattr(g, 'geoms', None) or [g]):
        if gg.area > 50: prism('bridge', list(gg.exterior.coords)[:-1], RIM + 22, RIM + 28, M['deck'], M['deck'])
# pin dropping onto the dam
dcx = sum(p[0] for p in dam_pts) / len(dam_pts)
bpy.ops.mesh.primitive_cone_add(radius1=0, radius2=22, depth=60, location=(dcx, dcy, 0)); pin = bpy.context.object; pin.data.materials.append(M['pin'])
bpy.ops.mesh.primitive_uv_sphere_add(radius=26, location=(0, 0, 34)); ball = bpy.context.object; ball.parent = pin; ball.data.materials.append(M['pin'])
for f, z in ((1, 1500), (70, 1500), (84, CREST + 32), (89, CREST + 62), (94, CREST + 32), (FR, CREST + 34)):
    pin.location = (dcx, dcy, z); pin.keyframe_insert('location', frame=f)
# camera: high over Lake Mead -> swoop down the canyon to a low view of the dam from downstream
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 26; cam.data.clip_end = 30000
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
for f, loc, t in ((1, (dcx + 300, dcy - 2900, 3300), (dcx, dcy + 200, 0)), (90, (dcx - 450, dcy - 1300, 1000), (dcx, dcy, 110)),
                  (FR, (dcx - 290, dcy - 430, 370), (dcx, dcy + 20, 95))):
    cam.location = loc; cam.keyframe_insert('location', frame=f); tgt.location = t; tgt.keyframe_insert('location', frame=f)
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
pos = {}
for f in range(start, end + 1):
    sc.frame_set(f)
    p = world_to_camera_view(sc, cam, pin.matrix_world.translation + Vector((0, 0, 70)))
    pos[f] = (p.x, 1 - p.y)
    path = f'{OUT}/f{f:04d}.png'
    if not os.path.exists(path): sc.render.filepath = path; bpy.ops.render.render(write_still=True)
pj = f'{OUT}/pin.json'; old = json.load(open(pj)) if os.path.exists(pj) else {}
old.update({str(k): v for k, v in pos.items()}); json.dump(old, open(pj, 'w')); print('done', start, end)
