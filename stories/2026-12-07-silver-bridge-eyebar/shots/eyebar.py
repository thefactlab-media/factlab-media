"""Silver Bridge payoff shot: the eyebar joint near the Ohio tower. Bar 330 (front) snaps at the eye, its partner
slips off the pin, then the joint falls. Realistic render, Poly Haven HDRI winter_lake_01 + metal textures.
Usage: python3 eyebar.py START END   (frames 1..180, 24 fps)"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import setup, world_hdri, sun, pbr, flat, bevel, render_range
FR = 180; SNAP = 40; SLIP0, SLIP1 = 54, 78; DROP = 84
sc = setup(samples=12, frames=FR)
sc.view_settings.exposure = -0.2
world_hdri(sc, 'winter_lake_01_2k.hdr', strength=0.9, rot=math.radians(150))
sun(energy=2.4, rot=(82, 0, 60), color=(1.0, 0.72, 0.5))
def alu_paint(name, rust=0.55, base=(0.60, 0.62, 0.66)):
    # aged aluminium paint: silver base, patches of rust from a noise mask, bump from the Poly Haven rusty_painted_metal normal map
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; L = nt.links.new; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 22; nz.inputs['Detail'].default_value = 8
    L(tc.outputs['Object'], nz.inputs['Vector'])
    cr = n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = rust; cr.color_ramp.elements[1].position = rust + 0.08
    L(nz.outputs['Fac'], cr.inputs['Fac'])
    mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*base, 1); mx.inputs[7].default_value = (0.23, 0.13, 0.08, 1)
    L(cr.outputs['Color'], mx.inputs['Factor']); L(mx.outputs[2], b.inputs['Base Color'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.38; mr.inputs['To Max'].default_value = 0.85
    L(cr.outputs['Color'], mr.inputs['Value']); L(mr.outputs['Result'], b.inputs['Roughness'])
    mm = n.new('ShaderNodeMapRange'); mm.inputs['To Min'].default_value = 0.65; mm.inputs['To Max'].default_value = 0.2
    L(cr.outputs['Color'], mm.inputs['Value']); L(mm.outputs['Result'], b.inputs['Metallic'])
    n2 = n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 140; n2.inputs['Detail'].default_value = 6; L(tc.outputs['Object'], n2.inputs['Vector'])
    bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.12; L(n2.outputs['Fac'], bp.inputs['Height'])
    bp2 = n.new('ShaderNodeBump'); bp2.inputs['Strength'].default_value = 0.35; L(cr.outputs['Color'], bp2.inputs['Height']); L(bp.outputs['Normal'], bp2.inputs['Normal'])
    L(bp2.outputs['Normal'], b.inputs['Normal'])
    return m
ALU = alu_paint('alu', 0.64)
RUSTP = alu_paint('rustp', 0.6, (0.55, 0.57, 0.61))
RAW = pbr('raw', 'rusty_metal_02', scale=3.0, tint=(1.6, 1.5, 1.45), rough_mul=1.0, bump=0.8, metallic=0.5)
PINM = alu_paint('pinm', 0.57, (0.50, 0.52, 0.56))
DARK = flat('dark', (0.05, 0.05, 0.06), rough=0.7, metallic=0.3)
R_IN, R_OUT, TH, W = 0.150, 0.43, 0.052, 0.305

def mk(name, verts, faces, mats):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for m in mats: o.data.materials.append(m)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in o.data.polygons: p.use_smooth = False
    return o

def sector(name, a0, a1, y, mats=(ALU,), segs=72, cap_mat=0):
    """annular sector (radians a0..a1) of the eye, thickness TH centred at y; ring in the XZ plane"""
    n = max(4, int(segs * (a1 - a0) / (2 * math.pi)) + 1); vs = []; fs = []
    full = abs((a1 - a0) - 2 * math.pi) < 1e-6
    for k in range(n + (0 if full else 1)):
        a = a0 + (a1 - a0) * k / n
        for r in (R_IN, R_OUT):
            for yy in (y - TH / 2, y + TH / 2): vs.append((r * math.cos(a), yy, r * math.sin(a)))
    m = n if full else n + 1
    for k in range(n):
        i, j = 4 * k, 4 * ((k + 1) % m)
        fs += [(i, i + 2, j + 2, j), (i + 1, j + 1, j + 3, i + 3), (i + 2, i + 3, j + 3, j + 2), (i, j, j + 1, i + 1)]
    if not full:
        e = 4 * n; fs += [(0, 1, 3, 2), (e, e + 2, e + 3, e + 1)]
    o = mk(name, vs, fs, mats)
    for k in range(n):  # smooth only the curved inner and outer faces; the plate faces stay flat
        o.data.polygons[4 * k + 2].use_smooth = True; o.data.polygons[4 * k + 3].use_smooth = True
    if not full and len(mats) > 1:  # break faces use the raw-steel material
        o.data.polygons[-1].material_index = 1; o.data.polygons[-2].material_index = 1
    return o

def shank(name, ang, y, L=16.0, s0=0.25, mats=(ALU,)):
    d = Vector((math.cos(ang), 0, math.sin(ang))); c = d * (s0 + L) / 2
    bpy.ops.mesh.primitive_cube_add(size=1, location=(c.x, y, c.z)); o = bpy.context.object; o.name = name
    o.scale = (L - s0, TH * 0.94, W * 0.98); o.rotation_euler = (0, -ang, 0)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    for m in mats: o.data.materials.append(m)
    bevel(o, 0.008, 2); return o

def neck(name, ang, y, mats=(ALU,)):  # flared transition from eye to shank
    d = Vector((math.cos(ang), 0, math.sin(ang))); nrm = Vector((-math.sin(ang), 0, math.cos(ang)))
    vs = []
    for s, w in ((0.30, 0.62), (0.75, W)):
        for sg in (-1, 1):
            for yy in (y - TH / 2, y + TH / 2):
                p = d * s + nrm * sg * w / 2; vs.append((p.x, yy, p.z))
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3,7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return mk(name, vs, fs, mats)

def parent(objs, name):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e)
    for o in objs: o.parent = e
    return e

JOINT = bpy.data.objects.new('joint', None); sc.collection.objects.link(JOINT)
A_ANG, B_ANG = math.radians(194), math.radians(14)
# link A (into the joint from the lower left): bar 330 in front (y=-0.17), its partner behind (y=+0.17)
out = A_ANG + math.pi  # outboard side of A's eyes (opposite the shank)
fr = sector('a1_frag', out - math.radians(62), out + math.radians(62), -0.17, (ALU, RAW))
a1_rest = [sector('a1_ring', out + math.radians(62), out - math.radians(62) + 2 * math.pi, -0.17, (ALU, RAW)), shank('a1_sh', A_ANG, -0.17)]
A1 = parent(a1_rest, 'A1'); A1.parent = JOINT; fr.parent = JOINT
A2 = parent([sector('a2_ring', 0, 2 * math.pi, 0.17), shank('a2_sh', A_ANG, 0.17)], 'A2'); A2.parent = JOINT
# link B (out of the joint toward the tower, upper right) and the hanger (down)
B = [sector('b1', 0, 2 * math.pi, -0.085, (RUSTP,)), shank('b1s', B_ANG, -0.085, mats=(RUSTP,)),
     sector('b2', 0, 2 * math.pi, 0.085, (RUSTP,)), shank('b2s', B_ANG, 0.085, mats=(RUSTP,)),
     sector('hg', 0, 2 * math.pi, 0.0, (ALU,)), shank('hgs', math.radians(270), 0.0, L=9)]
for o in B: o.parent = JOINT
# the pin with its nuts
bpy.ops.mesh.primitive_cylinder_add(radius=0.146, depth=0.56, vertices=48, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
pin = bpy.context.object; pin.data.materials.append(PINM); bevel(pin, 0.01, 2); pin.parent = JOINT; bpy.ops.object.shade_smooth()
for yy in (-0.29, 0.29):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.23, depth=0.06, vertices=6, location=(0, yy, 0), rotation=(math.radians(90), 0, 0))
    nut = bpy.context.object; nut.data.materials.append(PINM); bevel(nut, 0.01, 2); nut.parent = JOINT
bpy.ops.mesh.primitive_plane_add(size=6000, location=(0, 0, -24)); rv = bpy.context.object
WATER = flat('water', (0.035, 0.05, 0.075), rough=0.12, metallic=0.0); rv.data.materials.append(WATER)
# far-off context: the deck truss below and the next chain joint, as dark shapes
for x, z, sx, sz in ((-6, -9.5, 30, 0.9), (4, -9.5, 30, 0.9)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 3, z)); t = bpy.context.object; t.scale = (sx, 1.2, sz); t.data.materials.append(RUSTP)

def key(o, f, loc=None, rot=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
def ballistic(o, f0, f1, p0, v, w, g=-9.8, r0=(0, 0, 0), step=1):
    for f in range(f0, f1 + 1, step):
        t = (f - f0) / 24
        key(o, f, (p0[0] + v[0] * t, p0[1] + v[1] * t, p0[2] + v[2] * t + 0.5 * g * t * t), (r0[0] + w[0] * t, r0[1] + w[1] * t, r0[2] + w[2] * t))
# load tremor before the snap (tiny)
for f in range(1, SNAP + 1, 2):
    a = 0.0015 * (f / SNAP) ** 2
    key(JOINT, f, (0, 0, 0), (0, math.sin(f * 2.3) * a, 0))
key(JOINT, DROP, (0, 0, 0), (0, 0, 0))
# the snap: the outboard crescent of bar 330 flies out; the rest of the bar pulls away along its shank and drops
key(fr, SNAP, (0, 0, 0), (0, 0, 0))
ballistic(fr, SNAP + 1, FR, (0, 0, 0), (2.2, -1.6, 2.4), (5, 9, 3))
key(A1, SNAP, (0, 0, 0), (0, 0, 0))
dA = Vector((math.cos(A_ANG), 0, math.sin(A_ANG)))
ballistic(A1, SNAP + 1, FR, (0, 0, 0), (dA.x * 2.0, 0.25, dA.z * 2.0), (0, 0.35, 0))
# the partner slips along the pin and off its end, then goes too
key(A2, SLIP0, (0, 0, 0), (0, 0, 0))
for f in range(SLIP0 + 1, SLIP1 + 1):
    k = ((f - SLIP0) / (SLIP1 - SLIP0)) ** 2
    key(A2, f, (dA.x * 0.03 * k, 0.36 * k, dA.z * 0.03 * k), (math.radians(4) * k, 0, math.radians(3) * k))
ballistic(A2, SLIP1 + 1, FR, (dA.x * 0.03, 0.36, dA.z * 0.03), (dA.x * 3.0, 0.9, dA.z * 3.0 - 0.5), (0.3, 0.4, 0.2), r0=(math.radians(4), 0, math.radians(3)))
# nothing holds the joint now: it drops and swings
ballistic(JOINT, DROP + 1, FR, (0, 0, 0), (0.1, 0, 0.3), (0, -0.25, 0), g=-9.8)
# rust flakes and paint chips at the snap and at the slip
random.seed(4); FL = [flat('flake_r', (0.25, 0.11, 0.05), 0.8), flat('flake_p', (0.7, 0.72, 0.76), 0.4, 0.6)]
for n in range(70):
    f0 = SNAP if n < 45 else SLIP1 - 2
    bpy.ops.mesh.primitive_cube_add(size=1); c = bpy.context.object; s = random.uniform(0.006, 0.022); c.scale = (s, s * 0.3, s * random.uniform(0.6, 1.4))
    c.data.materials.append(FL[n % 2]); c.hide_render = True; c.keyframe_insert('hide_render', frame=1)
    c.hide_render = False; c.keyframe_insert('hide_render', frame=f0)
    a = random.uniform(-1.0, 1.2); sp = random.uniform(0.8, 3.0)
    p0 = (R_OUT * math.cos(out) * 0.9, -0.17 if n < 45 else 0.3, R_OUT * math.sin(out) * 0.9)
    ballistic(c, f0, FR, p0, (math.cos(a) * sp, random.uniform(-2.0, 0.6), math.sin(a) * sp + 1.0), (random.uniform(-20, 20), random.uniform(-20, 20), random.uniform(-20, 20)), step=2)
# camera: low 3/4 view, slow push; shake on the snap and on the drop; follows the joint down a little
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 22; cam.data.clip_start = 0.05
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
random.seed(9)
for f in range(1, FR + 1):
    k = min(1, f / SNAP)
    base = Vector((-1.45 + 0.25 * k, -2.0 + 0.4 * k, -1.55 + 0.12 * k))
    look = Vector((0.3, 0.05, -0.32))
    sh = 0.0
    if SNAP <= f < SNAP + 16: sh = 0.035 * (1 - (f - SNAP) / 16)
    if SLIP1 <= f < SLIP1 + 10: sh = max(sh, 0.015 * (1 - (f - SLIP1) / 10))
    if DROP <= f < DROP + 24: sh = max(sh, 0.05 * (1 - (f - DROP) / 24))
    jit = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * sh
    key(cam, f, base + jit); key(tgt, f, look + jit * 0.5)
if __name__ == '__main__':
    s, e = int(sys.argv[-2]), int(sys.argv[-1])
    render_range(sc, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'eyebar'), s, e)
