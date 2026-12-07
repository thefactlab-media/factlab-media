"""Shared Blender helpers for the Forgelore shots (Hoover Dam, Silver Bridge) (Forgelore)."""
import bpy, math, os
PH = os.environ.get('PH_DIR', '/tmp/claude-0/dl/ph')

def setup(samples=12, fps=24, frames=150):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples
    sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 2
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 50
    sc.render.fps = fps; sc.frame_start = 1; sc.frame_end = frames
    try: sc.view_settings.view_transform = 'AgX'
    except TypeError: sc.view_settings.view_transform = 'Filmic'
    sc.view_settings.look = 'None'
    return sc

def world_hdri(sc, name='quarry_01_2k.hdr', strength=1.0, rot=0.0):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; env = nt.nodes.new('ShaderNodeTexEnvironment')
    env.image = bpy.data.images.load(f'{PH}/{name}')
    mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord')
    mp.inputs['Rotation'].default_value[2] = rot
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    nt.links.new(env.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength

def sun(energy=3.0, rot=(50, 0, -40), color=(1.0, 0.86, 0.7)):
    s = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); bpy.context.scene.collection.objects.link(s)
    s.data.energy = energy; s.data.angle = math.radians(2.5); s.data.color = color
    s.rotation_euler = tuple(math.radians(a) for a in rot); return s

def pbr(name, tex, scale=1.0, tint=None, rough_mul=1.0, bump=0.4, metallic=0.0, proj='BOX'):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; L = nt.links.new
    b = n['Principled BSDF']; b.inputs['Metallic'].default_value = metallic
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    L(tc.outputs['Object'], mp.inputs['Vector'])
    def img(kind, non_color=False):
        p = f'{PH}/{tex}_{kind}.jpg'
        if not os.path.exists(p): return None
        t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p); t.projection = proj; t.projection_blend = 0.25
        if non_color: t.image.colorspace_settings.name = 'Non-Color'
        L(mp.outputs['Vector'], t.inputs['Vector']); return t
    d = img('diff')
    if d:
        if tint:
            mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1.0
            L(d.outputs['Color'], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); L(mx.outputs[2], b.inputs['Base Color'])
        else: L(d.outputs['Color'], b.inputs['Base Color'])
    r = img('rough', True)
    if r:
        mm = n.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = rough_mul
        L(r.outputs['Color'], mm.inputs[0]); L(mm.outputs[0], b.inputs['Roughness'])
    nm = img('nor', True)
    if nm:
        nn = n.new('ShaderNodeNormalMap'); nn.inputs['Strength'].default_value = bump
        L(nm.outputs['Color'], nn.inputs['Color']); L(nn.outputs['Normal'], b.inputs['Normal'])
    return m

def flat(name, rgb, rough=0.5, metallic=0.0, emit=None, es=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metallic
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m

def bevel(o, w=0.04, seg=2):
    md = o.modifiers.new('bev', 'BEVEL'); md.width = w; md.segments = seg; md.limit_method = 'ANGLE'

def ease_all(objs):
    for ob in objs:
        ad = getattr(ob, 'animation_data', None)
        if ad and ad.action and hasattr(ad.action, 'fcurves'):
            for fc in ad.action.fcurves:
                for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.easing = 'EASE_IN_OUT'

def render_range(sc, out, start, end):
    os.makedirs(out, exist_ok=True)
    for f in range(start, end + 1):
        p = f'{out}/f{f:04d}.png'
        if os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath = p; bpy.ops.render.render(write_still=True)
