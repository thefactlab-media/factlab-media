#!/usr/bin/env python3
"""Reusable Blender shots: the daily run writes a small JSON spec instead of a new Blender script.

Usage:
  python3 tools/blender_shots/shot.py <spec.json> --preview      4 quick frames -> <out>/preview.png (look at this, once)
  python3 tools/blender_shots/shot.py <spec.json> [START END]    render frames <out>/f0001.png ... (1-based, resumable)
Several processes can render different START END ranges at the same time.

Templates ("template" in the spec):
  push_in   camera slowly moves toward the subject (or away, with "reverse": true)
  orbit     camera circles the subject
  collapse  the subject breaks into pieces and falls (or blows apart with a bigger "push")
  flyover   camera flies low over a landscape of scattered models toward the subject
  walk_in   an animated character walks in from the side, stops, turns to camera and plays a second animation

Spec (only "template", "out" and "subject" are required; everything else has a sensible default):
{
  "template": "push_in",
  "out": "shots/rocket",                 # relative to the spec file's folder
  "seconds": 6, "fps": 24,
  "subject": "kenney:space-kit/rocketA", # any assets.py ref or a file path
  "size": 2,                             # subject's largest side, in metres (sets the scale of everything)
  "spin": 0,                             # degrees the subject turns during the shot
  "props": [{"model": "kenney:space-kit/rock", "at": [1.5, 0.8], "size": 0.6, "rot": 30}],
  "look": "cartoon",                     # "cartoon" (flat bright colours, true colour) or "real" (HDRI sky, filmic)
  "sky": "#8fd3ff",                      # cartoon: background colour
  "hdri": "ph-hdri:kloofendal_48d_partly_cloudy_puresky",   # real: sky + lighting
  "ground": "#7cc96b",                   # colour, "ph-tex:<id>" texture, or "none"
  "outline": true,                       # cartoon ink outline (default: on for cartoon)
  "transparent": false,                  # true: no sky, PNG with alpha, to lay over the 2D scene in scene.html
  "camera": {"angle": 25, "tilt": 12, "lens": 35, "from": 3.2, "to": 1.7},
  "samples": 12, "scale": 50             # render quality and size (% of 1080x1920)
}
Template extras:
  orbit:    camera.from = start angle offset (deg, default 0), camera.to = degrees travelled (default 120)
  collapse: "collapse": {"at": 0.3, "push": 1.0, "pieces": 3}  at = fraction of the shot when it breaks,
            push = 0 just crumbles, 3+ blows apart; pieces = grid cuts per side for a single solid model;
            top-level "gravity": 0 makes the pieces drift apart (space), 1 is normal
  flyover:  "scatter": {"models": ["kenney:nature-kit/tree_oak", ...], "count": 120, "size": [1, 3]},
            "length": 40 (metres flown), "height": 3 (camera height at the start)
  walk_in:  "walk": "walk", "then": "wave" (animation name parts), "stop": 0.6 (fraction of the shot spent
            walking), "face": 0 (extra yaw if the model does not face the camera)
"""
import bpy, bmesh, json, math, os, random, sys
from mathutils import Vector
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from assets import fetch  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args: sys.exit(__doc__)
SPEC_PATH = Path(args[0]).resolve(); S = json.loads(SPEC_PATH.read_text())
PREVIEW = "--preview" in sys.argv
BASE = SPEC_PATH.parent  # "out" is relative to the story folder when the spec sits in <story>/shots/
if BASE.name == "shots" and S["out"].startswith("shots/"): BASE = BASE.parent
OUT = (BASE / S["out"]).resolve()
FPS = S.get("fps", 24); N = int(round(S.get("seconds", 6) * FPS))
LOOK = S.get("look", "cartoon"); SIZE = float(S.get("size", 2)); CAM = S.get("camera", {})
random.seed(S.get("seed", 7))


def hexlin(h):  # "#rrggbb" (sRGB) -> linear RGB for Blender
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def ease(t): t = min(max(t, 0.0), 1.0); return t * t * (3 - 2 * t)


# ---------- scene ----------
def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import addon_utils
    for m in ("io_scene_gltf2", "io_scene_fbx"):
        try: addon_utils.enable(m, default_set=True)
        except Exception: pass
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = 4 if PREVIEW else S.get("samples", 12); sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    sc.render.resolution_percentage = 25 if PREVIEW else S.get("scale", 50)
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
    sc.render.film_transparent = bool(S.get("transparent"))
    sc.render.image_settings.color_mode = "RGBA" if S.get("transparent") else "RGB"
    try: sc.view_settings.view_transform = "Standard" if LOOK == "cartoon" else "AgX"
    except TypeError: sc.view_settings.view_transform = "Filmic"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
    if LOOK == "real":
        env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(str(fetch(S.get("hdri", "ph-hdri:kloofendal_48d_partly_cloudy_puresky"))))
        mp = nt.nodes.new("ShaderNodeMapping"); tc = nt.nodes.new("ShaderNodeTexCoord")
        mp.inputs["Rotation"].default_value[2] = math.radians(S.get("hdri_rot", 0))
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = S.get("hdri_strength", 1.0)
    else:
        bg.inputs["Color"].default_value = (*hexlin(S.get("sky", "#8fd3ff")), 1); bg.inputs["Strength"].default_value = 0.9
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); sc.collection.objects.link(sun)
    sun.data.energy = S.get("sun", 3.5 if LOOK == "cartoon" else 2.0); sun.data.angle = math.radians(8 if LOOK == "cartoon" else 2)
    sun.rotation_euler = (math.radians(48), 0, math.radians(-35))
    if S.get("outline", LOOK == "cartoon"):
        sc.render.use_freestyle = True; bpy.context.view_layer.use_freestyle = True; sc.render.line_thickness_mode = "ABSOLUTE"
        sc.render.line_thickness = 1.6 * sc.render.resolution_percentage / 50
        fs = bpy.context.view_layer.freestyle_settings
        lset = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("ink")
        if lset.linestyle is None: lset.linestyle = bpy.data.linestyles.new("ink")
        lset.linestyle.color = (0.05, 0.04, 0.06)
    return sc


def material_from(ref, scale=1.0):
    m = bpy.data.materials.new("ground"); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; b = n["Principled BSDF"]
    if ref.startswith("#"):
        b.inputs["Base Color"].default_value = (*hexlin(ref), 1); b.inputs["Roughness"].default_value = 0.9; return m
    diff = fetch(ref); stem = str(diff)[:-len("_diff.jpg")]
    tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    nt.links.new(tc.outputs["UV"], mp.inputs["Vector"])
    for kind, inp, non in (("diff", "Base Color", False), ("rough", "Roughness", True), ("nor", None, True)):
        p = f"{stem}_{kind}.jpg"
        if not os.path.exists(p): continue
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p); nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        if non: t.image.colorspace_settings.name = "Non-Color"
        if inp: nt.links.new(t.outputs["Color"], b.inputs[inp])
        else:
            nm = n.new("ShaderNodeNormalMap"); nt.links.new(t.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def ground(sc, extent):
    g = S.get("ground", "#7cc96b" if LOOK == "cartoon" else "ph-tex:aerial_rocks_02")
    if g == "none": return None
    bpy.ops.mesh.primitive_plane_add(size=extent * 2); pl = bpy.context.object; pl.name = "ground"
    pl.data.materials.append(material_from(g, scale=extent / 4)); return pl


def import_model(ref, size, at=(0, 0, 0), rot=0.0):
    """Import, scale so the largest side is `size` metres, stand it on z=0 at `at`. Returns (root empty, objects)."""
    path = str(fetch(ref)); before = set(bpy.data.objects); ext = path.rsplit(".", 1)[-1].lower()
    if ext in ("glb", "gltf"): bpy.ops.import_scene.gltf(filepath=path)
    elif ext == "fbx": bpy.ops.import_scene.fbx(filepath=path)
    elif ext == "obj": bpy.ops.wm.obj_import(filepath=path)
    else: sys.exit(f"cannot import {path}")
    new = [o for o in bpy.data.objects if o not in before]
    shapes = {pb.custom_shape for o in new if o.type == "ARMATURE" for pb in o.pose.bones if pb.custom_shape}
    for o in new:  # bone display helpers (e.g. the glTF importer's "Icosphere") are not part of the model
        if o.type == "ARMATURE":
            for pb in o.pose.bones: pb.custom_shape = None
    new = [o for o in new if o not in shapes]
    for sh in shapes: bpy.data.objects.remove(sh)
    for o in new:  # glTF characters: start from their first animation's pose, not the raw rest pose
        ad = o.animation_data
        if o.type == "ARMATURE" and bpy.data.actions:
            rest = next((a for a in bpy.data.actions if a.name.lower().split("|")[-1] in ("static", "idle", "t-pose")), bpy.data.actions[0])
            o.animation_data_create().action = rest
    root = bpy.data.objects.new("root", None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None or o.parent not in new: mw = o.matrix_world.copy(); o.parent = root; o.matrix_world = mw
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.evaluated_get(dg).bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    k = size / max(hi - lo); c = (lo + hi) / 2
    for o in root.children: o.location -= Vector((c.x, c.y, lo.z))
    root.scale = (k, k, k); root.location = Vector(at) if len(at) == 3 else Vector((*at, 0)); root.rotation_euler[2] = math.radians(rot)
    bpy.context.view_layer.update()
    return root, new


def camera(sc):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.lens = CAM.get("lens", 35); cam.data.clip_end = 2000; return cam


def aim(cam, pos, target):
    cam.location = Vector(pos); d = Vector(target) - Vector(pos)
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def orbit_pos(target, dist, yaw, tilt):
    y, t = math.radians(yaw), math.radians(tilt)
    return Vector(target) + Vector((math.sin(y) * math.cos(t), -math.cos(y) * math.cos(t), math.sin(t))) * dist


def add_props(sc):
    for p in S.get("props", []):
        import_model(p["model"], p.get("size", SIZE / 3), p.get("at", (0, 0)), p.get("rot", 0))


# ---------- templates ----------
def t_push_in(sc):
    root, _ = import_model(S["subject"], SIZE, rot=S.get("rot", 0)); add_props(sc); ground(sc, SIZE * 40)
    cam = camera(sc); tgt = Vector((0, 0, SIZE * CAM.get("aim", 0.45)))
    d0, d1 = SIZE * CAM.get("from", 3.2), SIZE * CAM.get("to", 1.7)
    if S.get("reverse"): d0, d1 = d1, d0
    a, tl, spin = CAM.get("angle", 25), CAM.get("tilt", 12), S.get("spin", 0)
    def update(f):
        e = ease((f - 1) / max(N - 1, 1))
        aim(cam, orbit_pos(tgt, d0 + (d1 - d0) * e, a + 6 * e, tl), tgt)
        root.rotation_euler[2] = math.radians(S.get("rot", 0) + spin * e)
    return update


def t_orbit(sc):
    root, _ = import_model(S["subject"], SIZE, rot=S.get("rot", 0)); add_props(sc); ground(sc, SIZE * 40)
    cam = camera(sc); tgt = Vector((0, 0, SIZE * CAM.get("aim", 0.45)))
    dist = SIZE * CAM.get("dist", 2.6); a0 = CAM.get("angle", 25) + CAM.get("from", 0); sweep = CAM.get("to", 120)
    def update(f):
        e = (f - 1) / max(N - 1, 1); e = 0.5 * e + 0.5 * ease(e)  # steady, slightly eased
        aim(cam, orbit_pos(tgt, dist, a0 + sweep * e, CAM.get("tilt", 14)), tgt)
    return update


def chop(ob, k):
    """Cut a mesh into a k*k*k grid of chunks (holes filled). Returns the new objects."""
    me = ob.data; xs = [v.co for v in me.vertices]
    lo = Vector((min(v.x for v in xs), min(v.y for v in xs), min(v.z for v in xs)))
    hi = Vector((max(v.x for v in xs), max(v.y for v in xs), max(v.z for v in xs)))
    sz = hi - lo; out = []
    cuts = [[lo[a] + sz[a] * (i / k + (random.uniform(-.12, .12) / k if 0 < i < k else 0)) for i in range(k + 1)] for a in range(3)]
    for i in range(k):
        for j in range(k):
            for l in range(k):
                bm = bmesh.new(); bm.from_mesh(me)
                for axis, (a, b) in enumerate(((cuts[0][i], cuts[0][i + 1]), (cuts[1][j], cuts[1][j + 1]), (cuts[2][l], cuts[2][l + 1]))):
                    for co, sign in ((a, -1), (b, 1)):
                        no = Vector((0, 0, 0)); no[axis] = sign; p = Vector((0, 0, 0)); p[axis] = co
                        r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=no, clear_outer=True)
                        edges = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
                        if edges:
                            try: bmesh.ops.triangle_fill(bm, edges=edges, use_beauty=True)
                            except Exception: pass
                if len(bm.verts) < 4: bm.free(); continue
                m2 = bpy.data.meshes.new("chunk"); bm.to_mesh(m2); bm.free()
                for mat in me.materials: m2.materials.append(mat)
                o2 = bpy.data.objects.new("chunk", m2); bpy.context.scene.collection.objects.link(o2); out.append(o2)
    bpy.data.objects.remove(ob); return out


def t_collapse(sc):
    C = S.get("collapse", {}); at = max(2, int(N * C.get("at", 0.3))); push = C.get("push", 1.0)
    root, objs = import_model(S["subject"], SIZE, rot=S.get("rot", 0)); add_props(sc)
    pieces = []
    for o in objs:  # bake transforms into the meshes, unparent
        if o.type != "MESH": continue
        mw = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(mw); o.matrix_world.identity()
        o.modifiers.clear(); pieces.append(o)
    for o in objs:
        if o.type != "MESH" and o.name in bpy.data.objects: bpy.data.objects.remove(o)
    if len(pieces) < 6:  # one solid model: cut it up
        pieces = [c for o in pieces for c in chop(o, C.get("pieces", 3))]
    for o in pieces:  # origin at each piece's centre
        c = sum((v.co for v in o.data.vertices), Vector()) / max(len(o.data.vertices), 1)
        o.data.transform(__import__("mathutils").Matrix.Translation(-c)); o.location = c
    pl = ground(sc, SIZE * 40)
    bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.point_cache.frame_start = 1; rw.point_cache.frame_end = N
    rw.substeps_per_frame = 10; rw.solver_iterations = 10
    sc.gravity = (0, 0, -9.81 * S.get("gravity", 1.0))  # "gravity": 0 for space (pieces drift apart)
    if pl is None:
        bpy.ops.mesh.primitive_plane_add(size=SIZE * 80); pl = bpy.context.object; pl.hide_render = True
    with bpy.context.temp_override(object=pl, active_object=pl, selected_objects=[pl]):
        bpy.ops.rigidbody.object_add(type="PASSIVE")
    pl.rigid_body.collision_shape = "BOX"; pl.rigid_body.friction = 0.8
    for o in pieces:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
            bpy.ops.rigidbody.object_add(type="ACTIVE")
        rb = o.rigid_body; rb.collision_shape = "CONVEX_HULL"; rb.mass = 1.0; rb.friction = 0.6; rb.collision_margin = 0.002
        rb.kinematic = True; rb.restitution = 0.15
    bpy.ops.object.effector_add(type="FORCE", location=(0, 0, SIZE * 0.25)); fld = bpy.context.object; fld.field.strength = 0
    bpy.ops.object.effector_add(type="TURBULENCE", location=(0, 0, SIZE * 0.5)); tur = bpy.context.object
    tur.field.strength = 0; tur.field.size = SIZE * 0.3
    cam = camera(sc); tgt = Vector((0, 0, SIZE * 0.35))
    d0, d1 = SIZE * CAM.get("from", 3.0), SIZE * CAM.get("to", 2.6)
    def update(f):
        for o in pieces: o.rigid_body.kinematic = f < at
        boost = 1.0 if at <= f < at + 4 else 0.0  # a short shove at the moment it breaks
        fld.field.strength = boost * (6 + 70 * push) * SIZE; tur.field.strength = boost * 20 * SIZE * (0.3 + push)
        e = ease((f - 1) / max(N - 1, 1))
        aim(cam, orbit_pos(tgt, d0 + (d1 - d0) * e, CAM.get("angle", 25), CAM.get("tilt", 10)), tgt)
    update.sequential = True  # physics: frames must be stepped in order
    return update


def t_flyover(sc):
    sub = S.get("subject"); root = import_model(sub, SIZE)[0] if sub else None; add_props(sc)
    L = S.get("length", 40.0); H = S.get("height", 3.0); ground(sc, max(L * 8, 400))
    sc_ = S.get("scatter", {}); ms = sc_.get("models", []); lo_s, hi_s = sc_.get("size", [1, 3])
    for i in range(sc_.get("count", 120) if ms else 0):
        x = random.uniform(-L * 0.45, L * 0.45); y = random.uniform(-L * 1.05, SIZE * 4)
        if abs(x) < 1.2 + abs(y) * 0.04 or (abs(x) < SIZE * 1.5 and y > -SIZE * 2): continue  # keep the flight path and the subject clear
        import_model(random.choice(ms), random.uniform(lo_s, hi_s), (x, y), random.uniform(0, 360))
    cam = camera(sc); end = Vector((0, -SIZE * CAM.get("to", 2.4), SIZE * 0.55))
    def update(f):
        e = ease((f - 1) / max(N - 1, 1)) * 0.85 + 0.15 * (f - 1) / max(N - 1, 1)
        pos = Vector((math.sin(e * 2.2) * 0.6, -L + (end.y + L) * e, H + (end.z - H) * e))
        look = Vector((0, pos.y + 12, 0)).lerp(Vector((0, 0, SIZE * 0.4)), ease(e * 1.2)) if sub else Vector((0, pos.y + 12, 0.5))
        aim(cam, pos, look)
    return update


def pick_action(word):
    acts = list(bpy.data.actions); w = word.lower()
    for test in (lambda n: n == w, lambda n: n.endswith("|" + w) or n.endswith("_" + w), lambda n: w in n):
        for a in acts:
            if test(a.name.lower()): return a
    print("animations in this model:", ", ".join(a.name for a in acts)); return acts[0] if acts else None


def t_walk_in(sc):
    root, objs = import_model(S["subject"], SIZE); add_props(sc); ground(sc, SIZE * 40)
    arm = next((o for o in objs if o.type == "ARMATURE"), None)
    stop = int(N * S.get("stop", 0.6)); face = S.get("face", 0)
    if arm:
        ad = arm.animation_data_create(); ad.action = None
        for tr in list(ad.nla_tracks): ad.nla_tracks.remove(tr)
        def strip(action, start, end, name):
            tr = ad.nla_tracks.new(); s = tr.strips.new(name, int(start), action)
            if hasattr(s, "action_slot") and s.action_slot is None and len(getattr(action, "slots", [])): s.action_slot = action.slots[0]
            ln = max(s.action_frame_end - s.action_frame_start, 1); s.repeat = max((end - start) / ln, 0.1)
            s.extrapolation = "HOLD"; return s
        walk = pick_action(S.get("walk", "walk")); then = pick_action(S.get("then", "idle"))
        if walk: strip(walk, 1, stop, "walk")
        if then: strip(then, stop, N + 1, "then")
    dist = SIZE * CAM.get("dist", 2.6); tgt = Vector((0, 0, SIZE * 0.5)); x0 = -dist * 0.9
    cam = camera(sc); aim(cam, orbit_pos(tgt, dist, CAM.get("angle", 0), CAM.get("tilt", 6)), tgt)
    def update(f):
        w = min((f - 1) / max(stop - 1, 1), 1.0)
        root.location.x = x0 * (1 - w)
        turn = ease((f - stop) / 8) if f > stop else 0.0
        root.rotation_euler[2] = math.radians(face + 90 * (1 - turn))
    return update


TEMPLATES = {"push_in": t_push_in, "orbit": t_orbit, "collapse": t_collapse, "flyover": t_flyover, "walk_in": t_walk_in}


def main():
    sc = setup()
    t = S.get("template")
    if t not in TEMPLATES: sys.exit(f"template must be one of {', '.join(TEMPLATES)}")
    update = TEMPLATES[t](sc)
    seq = getattr(update, "sequential", False)
    if PREVIEW:
        frames = sorted({1, N // 3, 2 * N // 3, N}); d = OUT / "_preview"; d.mkdir(parents=True, exist_ok=True); done = []
        for f in range(1, N + 1):
            if not seq and f not in frames: continue
            update(f); sc.frame_set(f)
            if f in frames:
                sc.render.filepath = str(d / f"p{f:04d}.png"); bpy.ops.render.render(write_still=True); done.append(sc.render.filepath)
        sheet = OUT / "preview.png"
        os.system(f"ffmpeg -loglevel error -y " + " ".join(f"-i '{p}'" for p in done) +
                  f" -filter_complex 'hstack=inputs={len(done)}' '{sheet}'")
        print(f"preview: {sheet}  (frames {frames} of {N})"); return
    a, b = (int(args[1]), int(args[2])) if len(args) >= 3 else (1, N)
    OUT.mkdir(parents=True, exist_ok=True)
    for f in range(1 if seq else a, b + 1):
        p = OUT / f"f{f:04d}.png"
        update(f); sc.frame_set(f)
        if f < a or p.exists(): continue
        sc.render.filepath = str(p); bpy.ops.render.render(write_still=True)
    print(f"done: frames {a}-{b} in {OUT}")


main()
