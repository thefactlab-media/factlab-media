# Blender macro of a tape measure hook sliding out and in by its own thickness (1/16 in).
# usage: python3 hook.py OUTDIR START END [preview]   (1 Blender unit = 1 cm)
import bpy, bmesh, sys, math, json, os
from mathutils import Vector
OUT=sys.argv[1]; F0=int(sys.argv[2]); F1=int(sys.argv[3]); PREVIEW=len(sys.argv)>4
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
HDRI=os.path.expanduser("~/.cache/shot_assets/ph/brown_photostudio_02_2k.hdr")
PLANK=os.path.expanduser("~/.cache/shot_assets/ph/brown_planks_03_diff.jpg")
BLADE=os.path.join(ROOT,"assets","blade.png")
T=0.15875   # 1/16 inch in cm = hook thickness = slide
KEYS=[(0,0),(0.5,0),(1.1,1),(1.8,1),(2.4,0),(3.2,0),(3.9,1),(7.5,1)]   # (seconds, 0=pushed in, 1=pulled out)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.cycles.preview_samples=4
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=75
sc.render.fps=24; sc.frame_start=1; sc.frame_end=180
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'
def mat(name,col,met=0.0,rough=0.5,img=None,bump=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links
    b=n["Principled BSDF"]; b.inputs["Metallic"].default_value=met; b.inputs["Roughness"].default_value=rough
    if img:
        t=n.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(img); l.new(t.outputs["Color"],b.inputs["Base Color"])
        if name=="plank":
            tc_=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(0.09,0.09,0.09)
            l.new(tc_.outputs["Object"],mp.inputs["Vector"]); l.new(mp.outputs["Vector"],t.inputs["Vector"]); t.projection='BOX'; t.projection_blend=0.2
    else: b.inputs["Base Color"].default_value=col
    if bump:
        nz=n.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=900; nz.inputs["Detail"].default_value=8
        bp=n.new("ShaderNodeBump"); bp.inputs["Strength"].default_value=bump; bp.inputs["Distance"].default_value=0.01
        l.new(nz.outputs["Fac"],bp.inputs["Height"]); l.new(bp.outputs["Normal"],b.inputs["Normal"])
    return m
# world
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; wn=w.node_tree.nodes
e=wn.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(HDRI)
lp=wn.new("ShaderNodeLightPath"); mx=wn.new("ShaderNodeMixRGB"); dk=wn.new("ShaderNodeBackground"); dk.inputs["Color"].default_value=(0.10,0.075,0.05,1)
wn["Background"].inputs["Strength"].default_value=0.8
w.node_tree.links.new(e.outputs["Color"],wn["Background"].inputs["Color"])
mb=wn.new("ShaderNodeMixShader"); out=wn["World Output"]
w.node_tree.links.new(lp.outputs["Is Camera Ray"],mb.inputs["Fac"]); w.node_tree.links.new(wn["Background"].outputs["Background"],mb.inputs[1]); w.node_tree.links.new(dk.outputs["Background"],mb.inputs[2])
w.node_tree.links.new(mb.outputs["Shader"],out.inputs["Surface"])
# plank
bpy.ops.mesh.primitive_cube_add(); pl=bpy.context.object; pl.scale=(10,1.9,0.3); pl.location=(-10.15,0,-0.32)
bpy.ops.object.transform_apply(scale=True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.cube_project(cube_size=6); bpy.ops.object.mode_set(mode='OBJECT')
pl.data.materials.append(mat("plank",None,0,0.6,img=PLANK))
# blade: curved grid, textured
nx,ny=80,12; LENB=8.0; WB=2.54
bm=bmesh.new(); uv=bm.loops.layers.uv.new()
vs=[[bm.verts.new((-LENB+LENB*i/nx,-WB/2+WB*j/ny,0.10*((-WB/2+WB*j/ny)/(WB/2))**2)) for j in range(ny+1)] for i in range(nx+1)]
for i in range(nx):
    for j in range(ny):
        f=bm.faces.new((vs[i][j],vs[i+1][j],vs[i+1][j+1],vs[i][j+1]))
        for lp in f.loops:
            v=lp.vert.co; lp[uv].uv=((v.x+LENB)/LENB,(v.y+WB/2)/WB)
bme=bpy.data.meshes.new("blade"); bm.to_mesh(bme); bd=bpy.data.objects.new("blade",bme); sc.collection.objects.link(bd)
for p in bd.data.polygons: p.use_smooth=True
sd=bd.modifiers.new("s","SOLIDIFY"); sd.thickness=0.02; sd.offset=-1
bd.data.materials.append(mat("blade",None,0.25,0.38,img=BLADE))
# hook parent
hook=bpy.data.objects.new("hook",None); sc.collection.objects.link(hook)
# L profile (x,z) relative to hook origin (lip inner face), extruded along y
Z0,Z1=0.125,0.125+T; HW=1.3
prof=[(-1.3,Z0),(0,Z0),(0,-0.9),(T,-0.9),(T,Z1),(-1.3,Z1)]
bm=bmesh.new(); a=[bm.verts.new((x,-HW,z)) for x,z in prof]; f=bm.faces.new(a)
r=bmesh.ops.extrude_face_region(bm,geom=[f]); vv=[g for g in r["geom"] if isinstance(g,bmesh.types.BMVert)]
bmesh.ops.translate(bm,verts=vv,vec=(0,2*HW,0)); bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
me=bpy.data.meshes.new("hookm"); bm.to_mesh(me); hp=bpy.data.objects.new("hookplate",me); sc.collection.objects.link(hp); hp.parent=hook
RX=[-0.45,-0.95]; SL,SW=2*0.13+T,0.30
for k,rx in enumerate(RX):
    bpy.ops.mesh.primitive_cube_add(); c=bpy.context.object; c.name=f"cut{k}"; c.scale=(SL/2,SW/2,0.5); c.location=(rx-0.08,0,Z0+0.1)
    c.parent=hook; c.display_type='WIRE'; c.hide_render=True
    bo=hp.modifiers.new(f"b{k}","BOOLEAN"); bo.operation='DIFFERENCE'; bo.object=c; bo.solver='EXACT'
bv=hp.modifiers.new("bev","BEVEL"); bv.width=0.012; bv.segments=2; bv.limit_method='ANGLE'
for p in hp.data.polygons: p.use_smooth=False
hp.data.materials.append(mat("steel",(0.55,0.56,0.58,1),1.0,0.42,bump=0.04))
steel2=mat("rivet",(0.35,0.36,0.38,1),1.0,0.28)
for rx in RX:
    bpy.ops.mesh.primitive_cylinder_add(radius=0.13,depth=0.5,location=(rx,0,0.12),vertices=24); s=bpy.context.object; s.data.materials.append(steel2)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.19,location=(rx,0,Z1),segments=32,ring_count=16); h=bpy.context.object; h.scale=(1,1,0.5); h.data.materials.append(steel2)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.19,depth=0.03,location=(rx,0,-0.03),vertices=24); fl=bpy.context.object; fl.data.materials.append(steel2)
    for o in (s,h,fl):
        for p in o.data.polygons: p.use_smooth=True
# animation of the hook slide
for s,v in KEYS:
    hook.location=(T*v,0,0); hook.keyframe_insert("location",index=0,frame=1+round(s*24))
# lights
bpy.ops.object.light_add(type='AREA',location=(3,-4,5)); k=bpy.context.object; k.data.energy=500; k.data.size=4; k.rotation_euler=(math.radians(35),math.radians(20),0)
bpy.ops.object.light_add(type='AREA',location=(-4,3,3)); k2=bpy.context.object; k2.data.energy=180; k2.data.size=6
# camera: slow dolly and drift
tg=bpy.data.objects.new("tg",None); sc.collection.objects.link(tg); tg.location=(-0.25,0,-0.2)
cam=bpy.data.cameras.new("c"); cam.lens=62; cam.shift_y=-0.1; cam.dof.use_dof=True; cam.dof.focus_object=tg; cam.dof.aperture_fstop=3.2
co=bpy.data.objects.new("cam",cam); sc.collection.objects.link(co); sc.camera=co
tc=co.constraints.new("TRACK_TO"); tc.target=tg; tc.track_axis='TRACK_NEGATIVE_Z'; tc.up_axis='UP_Y'
def campos(d,az,el): return (-0.2+d*math.sin(math.radians(az))*math.cos(math.radians(el)),-d*math.cos(math.radians(az))*math.cos(math.radians(el)),-0.2+d*math.sin(math.radians(el)))
for fr,(d,az,el) in {1:(11.0,22,14),60:(9.0,16,11),120:(7.8,12,9),180:(7.0,9,8)}.items():
    co.location=campos(d,az,el); co.keyframe_insert("location",frame=fr)
if PREVIEW:
    sc.render.resolution_percentage=40; sc.cycles.samples=8
    for fr in (1,40,70,120):
        sc.frame_set(fr); sc.render.filepath=os.path.join(OUT,f"p{fr:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    os.makedirs(OUT,exist_ok=True)
    for fr in range(F0,F1+1):
        p=os.path.join(OUT,f"f{fr:04d}.png")
        if os.path.exists(p): continue
        sc.frame_set(fr); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
