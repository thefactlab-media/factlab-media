"""3D map swoop of the Quebec Bridge site from OpenStreetMap shapes. Usage: python3 map3d.py START END"""
import bpy, bmesh, json, math, sys, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from shapely.geometry import LineString, box as sbox

start, end = int(sys.argv[-2]), int(sys.argv[-1])
D = json.load(open('/home/claude/map/scene.json'))
OUT = '/home/claude/map/frames2'; os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 8; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 2; sc.render.resolution_percentage = 50
sc.view_settings.view_transform = 'Standard'
sc.render.film_transparent = True
sc.render.fps = 30; sc.frame_start = 1; sc.frame_end = 105
world = bpy.data.worlds.new("w"); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.95, 0.92, 0.86, 1); world.node_tree.nodes['Background'].inputs[1].default_value = 0.55
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sc.collection.objects.link(sun)
sun.data.energy = 3.2; sun.data.angle = math.radians(4); sun.rotation_euler = (math.radians(42), 0, math.radians(-35))

def mat(name, rgb):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*[c ** 2.2 for c in rgb], 1); b.inputs['Roughness'].default_value = 0.85; return m
M = {k: mat(k, v) for k, v in {
    'land': (0.909, 0.878, 0.808), 'water': (0.55, 0.69, 0.80), 'green': (0.76, 0.83, 0.68), 'road': (1.0, 1.0, 1.0),
    'bridge_road': (0.97, 0.97, 0.97), 'bld': (0.80, 0.78, 0.75), 'rail': (0.55, 0.53, 0.50), 'hero': (1.0, 0.42, 0.10), 'pin': (0.90, 0.20, 0.15)}.items()}

def flat_mesh(name, polys, z, material, extrude=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    for pts in polys:
        if len(pts) < 3: continue
        vs = [bm.verts.new((x, y, z)) for x, y in pts]
        if not extrude:
            import numpy as np, mapbox_earcut as ec
            tri = ec.triangulate_float64(np.array(pts, dtype=np.float64), np.array([len(pts)], dtype=np.uint32))
            for i in range(0, len(tri), 3):
                try: bm.faces.new([vs[tri[i]], vs[tri[i + 1]], vs[tri[i + 2]]])
                except ValueError: pass
            continue
        try:
            f = bm.faces.new(vs)
        except ValueError:
            continue
        if extrude:
            r = bmesh.ops.extrude_face_region(bm, geom=[f])
            for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z += extrude if not isinstance(extrude, list) else 0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.05)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.05)
    for f in [f for f in bm.faces if f.calc_area() < 0.01]: bm.faces.remove(f)
    bm.normal_update()
    for f in bm.faces:
        if not extrude and f.normal.z < 0: f.normal_flip()
    if extrude: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(material); return o

x0, y0, x1, y1 = D['frame']; FRAME = sbox(x0, y0, x1, y1)
flat_mesh('land', [[(x0 - 8000, y0 - 8000), (x1 + 8000, y0 - 8000), (x1 + 8000, y1 + 8000), (x0 - 8000, y1 + 8000)]], 0.0, M['land'])
# ground texture: a 2D map image (water, parks, roads) on a plane the size of the frame
bpy.ops.mesh.primitive_plane_add(size=1, location=((x0 + x1) / 2, (y0 + y1) / 2, 0.3)); gp = bpy.context.object
gp.scale = (x1 - x0, y1 - y0, 1)
gm = bpy.data.materials.new('groundtex'); gm.use_nodes = True; nn = gm.node_tree.nodes
it = nn.new('ShaderNodeTexImage'); it.image = bpy.data.images.load('/home/claude/map/ground.png'); it.interpolation = 'Cubic'
nn['Principled BSDF'].inputs['Roughness'].default_value = 0.9
gm.node_tree.links.new(it.outputs['Color'], nn['Principled BSDF'].inputs['Base Color']); gp.data.materials.append(gm)
# roads as buffered ribbons; bridge roads lifted to deck height
def ribbons(items, width_key, z):
    polys = []
    for r in items:
        g = LineString(r['pts']).intersection(FRAME)
        if g.is_empty: continue
        g = g.buffer(r.get(width_key, 4) / 2 if width_key else 2.2, cap_style=2, join_style=2)
        for gg in (getattr(g, 'geoms', None) or [g]):
            if gg.area > 0: polys.append(list(gg.exterior.coords)[:-1])
    return polys
flat_mesh('bridges', ribbons([r for r in D['roads'] if r['bridge']], 'w', 0), 38.0, M['bridge_road'], extrude=2.5)
# buildings: each footprint extruded to its height
me = bpy.data.meshes.new('bld'); bm = bmesh.new()  # buildings
for bd in D['buildings']:
    pts = bd['pts']
    if len(pts) < 3: continue
    try:
        f = bm.faces.new([bm.verts.new((x, y, 0.5)) for x, y in pts])
    except ValueError:
        continue
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z += bd['h']
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
o = bpy.data.objects.new('bld', me); sc.collection.objects.link(o); o.data.materials.append(M['bld'])

# hero: the Quebec Bridge (deck + piers + two cantilever truss humps), in the brand orange
bp = D['bridge'][0]['pts']
bl = LineString(bp + [bp[0]]); mrr = bl.minimum_rotated_rectangle
xs, ys = zip(*bp); cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
# long axis
c = list(mrr.exterior.coords)[:4]
e1 = Vector((c[1][0] - c[0][0], c[1][1] - c[0][1], 0)); e2 = Vector((c[2][0] - c[1][0], c[2][1] - c[1][1], 0))
ax = e1 if e1.length > e2.length else e2; L = ax.length; ax.normalize(); W = min(e1.length, e2.length)
ang = math.atan2(ax.y, ax.x)
hero = bpy.data.objects.new('hero', None); sc.collection.objects.link(hero); hero.location = (cx, cy, 0); hero.rotation_euler = (0, 0, ang)
def box(name, loc, size, m, parent=hero):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); b = bpy.context.object; b.name = name; b.scale = size
    b.data.materials.append(m); b.parent = parent; return b
box('deck', (0, 0, 44), (L, max(W, 22), 3), M['hero'])
span = 549.0; half = span / 2
def truss(px, anchor, channel, top):
    me = bpy.data.meshes.new('truss'); bm = bmesh.new()
    prof = [(px - anchor, 45.5), (px, 45.5 + top), (px + channel, 45.5), (px + channel - 30, 45.5), (px, 45.5 + top - 32), (px - anchor + 30, 45.5)]
    vs = [bm.verts.new((x, -12, z)) for x, z in prof]; f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.y += 24
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('truss', me); sc.collection.objects.link(o); o.data.materials.append(M['hero']); o.parent = hero
for s_ in (-1, 1):
    box('pier', (s_ * half, 0, 21), (26, 32, 42), M['hero'])
    truss(s_ * half, 157, 177, 58) if s_ < 0 else truss(s_ * half, 177, 157, 58)
box('susp', (0, 0, 48), (195, 24, 6), M['hero'])  # suspended centre span

# pin that drops onto the bridge
bpy.ops.mesh.primitive_cone_add(radius1=0, radius2=26, depth=70, location=(cx, cy, 0)); pin = bpy.context.object; pin.data.materials.append(M['pin'])
bpy.ops.mesh.primitive_uv_sphere_add(radius=30, location=(0, 0, 40)); ball = bpy.context.object; ball.parent = pin; ball.data.materials.append(M['pin'])
for f, z in ((1, 900), (34, 900), (46, 175), (50, 205), (54, 175), (105, 178)):
    pin.location = (cx, cy, z); pin.keyframe_insert('location', frame=f)

# camera: high wide overview -> swoop down and around to a low view of the bridge
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 28; cam.data.clip_end = 20000
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
for f, loc, t in ((1, (300, -2600, 2900), (0, 0, 0)), (60, (1050, -1250, 900), (cx, cy, 40)), (105, (820, -760, 520), (cx, cy, 50))):
    cam.location = loc; cam.keyframe_insert('location', frame=f); tgt.location = t; tgt.keyframe_insert('location', frame=f)
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
for ob in (cam, tgt, pin):
    if ob.animation_data and ob.animation_data.action and hasattr(ob.animation_data.action, 'fcurves'):
        for fc in ob.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.easing = 'EASE_IN_OUT'

pos = {}
for f in range(start, end + 1):
    sc.frame_set(f)
    p = world_to_camera_view(sc, cam, pin.matrix_world.translation + Vector((0, 0, 90)))
    pos[f] = (p.x, 1 - p.y)
    path = f'{OUT}/f{f:04d}.png'
    if not os.path.exists(path):
        sc.render.filepath = path; bpy.ops.render.render(write_still=True)
old = json.load(open('/home/claude/map/pin.json')) if os.path.exists('/home/claude/map/pin.json') else {}
old.update({str(k): v for k, v in pos.items()}); json.dump(old, open('/home/claude/map/pin.json', 'w'))
print('done', start, end)
