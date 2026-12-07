"""Shot 'cols': Hoover Dam columns rising in 5 ft lifts inside Black Canyon. Usage: python3 cols.py START END"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from common import *
start, end = int(sys.argv[-2]), int(sys.argv[-1])
FR = 156
sc = setup(samples=10, frames=FR)
world_hdri(sc, strength=0.9, rot=1.2)
sun(4.5, (32, 0, -35))
random.seed(1933)
CON = pbr('concrete', 'concrete_layers', scale=0.25, tint=(0.93, 0.88, 0.80), bump=0.5)
WET = pbr('wet', 'concrete_layers', scale=0.25, tint=(0.55, 0.52, 0.48), rough_mul=0.45, bump=0.3)
ROCK = pbr('rock', 'cliff_side', scale=0.06, tint=(0.95, 0.70, 0.55), bump=0.9)
WOOD = pbr('wood', 'wooden_rough_planks', scale=0.4, tint=(0.75, 0.55, 0.38), bump=0.5)
STEEL = pbr('steel', 'rusty_metal_02', scale=0.5, tint=(0.45, 0.45, 0.47), metallic=0.8, rough_mul=0.8)
# canyon floor + walls (big displaced slabs)
def slab(name, loc, size, rot, mat, sub=5, disp=2.5):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    m = o.modifiers.new('sub', 'SUBSURF'); m.subdivision_type = 'SIMPLE'; m.levels = sub; m.render_levels = sub
    tx = bpy.data.textures.new(name + 't', 'CLOUDS'); tx.noise_scale = 6.0; tx.noise_depth = 3
    d = o.modifiers.new('d', 'DISPLACE'); d.texture = tx; d.strength = disp; d.texture_coords = 'GLOBAL'
    o.data.materials.append(mat); return o
slab('floor', (0, 0, -1.0), (120, 140, 2), (0, 0, 0), ROCK, sub=4, disp=0.6)
slab('wallL', (-40, 0, 40), (34, 220, 140), (0, math.radians(-14), 0), ROCK, sub=6, disp=5)
slab('wallR', (41, 0, 40), (34, 220, 140), (0, math.radians(15), 0), ROCK, sub=6, disp=5)
slab('back', (0, 75, 40), (120, 30, 140), (math.radians(8), 0, 0), ROCK, sub=6, disp=5)
# grid of columns: 5 across the canyon, 6 deep; each rises by 0.5 (5 ft) lifts
W, G, LIFT = 6.0, 0.35, 0.55
cols = []
for i in range(6):
    for j in range(7):
        x = (i - 2.5) * (W + G); y = (j - 3) * (W + G)
        h = 3 + random.choice([0, 3, 6, 9, 12, 15]) * LIFT + (2.5 - abs(i - 2.5)) * 0.8
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0)); c = bpy.context.object
        c.data.transform(__import__('mathutils').Matrix.Translation((0, 0, 0.5)))
        c.scale = (W, W, h); bevel(c, 0.05); c.data.materials.append(CON)
        # wet top lift + wooden form ring on some columns
        times = sorted(random.sample(range(10, FR - 20), random.randint(2, 4)))
        hh = h; c.keyframe_insert('scale', frame=1)
        top = None
        if random.random() < 0.55:
            bpy.ops.mesh.primitive_cube_add(size=1); top = bpy.context.object; top.data.materials.append(WET)
            top.scale = (W - 0.15, W - 0.15, LIFT)
            frm = []
            for sx, sy, ox, oy in ((W + .12, .1, 0, W / 2 + .03), (W + .12, .1, 0, -W / 2 - .03), (.1, W + .12, W / 2 + .03, 0), (.1, W + .12, -W / 2 - .03, 0)):
                bpy.ops.mesh.primitive_cube_add(size=1); b = bpy.context.object; b.scale = (sx, sy, LIFT + .25); b.data.materials.append(WOOD); b.parent = top; b.location = (ox / (W - .15), oy / (W - .15), 0); b.scale = (sx / (W - .15), sy / (W - .15), 1 + .25 / LIFT)
        for tf in times:
            c.scale = (W, W, hh); c.keyframe_insert('scale', frame=tf)
            hh += LIFT; c.scale = (W, W, hh); c.keyframe_insert('scale', frame=tf + 6)
            if top:
                top.location = (x, y, hh - LIFT * 1.5); top.keyframe_insert('location', frame=tf)
                top.location = (x, y, hh + LIFT * 0.5 - 0.02); top.keyframe_insert('location', frame=tf + 6)
        if top and not times: top.location = (x, y, hh + LIFT * .5)
        if top:
            top.location = top.location; 
            if not top.animation_data: top.location = (x, y, h + LIFT * .5 - .02); top.keyframe_insert('location', frame=1)
            else:
                top.location = (x, y, h + LIFT * .5 - .02); top.keyframe_insert('location', frame=1)
        cols.append(c)
# concrete bucket on a cable, lowering onto the centre-front column
bpy.ops.mesh.primitive_cylinder_add(radius=1.1, depth=2.4, vertices=24); bk = bpy.context.object; bk.data.materials.append(STEEL); bevel(bk, 0.06)
bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=80, location=(0, 0, 41)); cab = bpy.context.object; cab.parent = bk; cab.data.materials.append(STEEL)
for f, z in ((1, 34), (90, 19), (FR, 18.2)):
    bk.location = (W / 2 + G, -15, z + 6); bk.keyframe_insert('location', frame=f)
# dust motes
bpy.ops.mesh.primitive_plane_add(size=50, location=(0, 0, 14)); em = bpy.context.object
ps = em.modifiers.new('p', 'PARTICLE_SYSTEM').particle_system.settings
ps.count = 450; ps.frame_start = -100; ps.frame_end = 1; ps.lifetime = 400; ps.normal_factor = 0.0; ps.effector_weights.gravity = 0.0
ps.factor_random = 0.25; ps.render_type = 'OBJECT'; ps.particle_size = 0.035; ps.size_random = 0.6
bpy.ops.mesh.primitive_ico_sphere_add(radius=1, subdivisions=1, location=(0, 0, -50)); mote = bpy.context.object
mote.data.materials.append(flat('dust', (1, .9, .75), emit=(1, .85, .6), es=1.5)); ps.instance_object = mote
em.hide_render = False; em.show_instancer_for_render = False
# camera: low downstream angle, slow push and drift
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 18; cam.data.clip_end = 1000
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
for f, loc, t in ((1, (4, -36, 30), (0, 5, 1)), (FR, (-2, -27, 24), (0, 6, 2))):
    cam.location = loc; cam.keyframe_insert('location', frame=f); tgt.location = t; tgt.keyframe_insert('location', frame=f)
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
render_range(sc, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cols'), start, end)
print('done', start, end)
