# Blender shot: Saturn V climbing through storm cloud, two lightning strikes (line 9).
# usage: python3 strike.py OUTDIR START END [preview]   (1 Blender unit = 1 m)
import bpy, bmesh, sys, math, os, random
from mathutils import Vector
OUT=sys.argv[1]; F0=int(sys.argv[2]); F1=int(sys.argv[3]); PREVIEW=len(sys.argv)>4
HDRI=os.path.expanduser("~/.cache/shot_assets/ph/approaching_storm_2k.hdr")
FPS=24; random.seed(1969)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
sc.cycles.samples=12; sc.cycles.use_denoising=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=50
sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=176
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'
def mat(name,col,met=0.0,rough=0.5,emit=None,es=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=col; b.inputs["Metallic"].default_value=met; b.inputs["Roughness"].default_value=rough
    if emit: b.inputs["Emission Color"].default_value=emit; b.inputs["Emission Strength"].default_value=es
    return m
# world
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links
env=n.new("ShaderNodeTexEnvironment"); env.image=bpy.data.images.load(HDRI)
tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); l.new(tc.outputs["Generated"],mp.inputs["Vector"]); l.new(mp.outputs["Vector"],env.inputs["Vector"])
mp.inputs["Rotation"].default_value=(math.radians(8),0,math.radians(200))
hue=n.new("ShaderNodeHueSaturation"); hue.inputs["Saturation"].default_value=0.55; hue.inputs["Value"].default_value=0.32
l.new(env.outputs["Color"],hue.inputs["Color"]); l.new(hue.outputs["Color"],n["Background"].inputs["Color"])
bg=n["Background"]; bg.inputs["Strength"].default_value=0.9
def keyw(f,v): bg.inputs["Strength"].default_value=v; bg.inputs["Strength"].keyframe_insert("default_value",frame=f)
# rocket: z up, base at z=0 (engine plane)
parts=[]
def cyl(name,r1,r2,h,z,mt):
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=r1,radius2=r2,depth=h,location=(0,0,z+h/2))
    o=bpy.context.object; o.name=name; o.data.materials.append(mt); bpy.ops.object.shade_smooth(); parts.append(o); return o
white=mat("white",(0.82,0.82,0.80,1),0.2,0.45); black=mat("black",(0.02,0.02,0.02,1),0.1,0.5); grey=mat("grey",(0.35,0.35,0.37,1),0.8,0.35)
cyl("S-IC",5.05,5.05,42,0,white); cyl("inter1",5.05,5.05,6,42,black)
cyl("S-II",5.05,5.05,25,48,white); cyl("inter2",5.05,3.3,5,73,white)
cyl("S-IVB",3.3,3.3,18,78,white); cyl("IU",3.3,3.3,1.5,96,black)
cyl("SM",3.3,1.95,5,97.5,grey); cyl("CM",1.95,0.45,3.2,102.5,grey)
for z in (8,20,32): cyl("band",5.07,5.07,2.2,z,black)   # roll-pattern bands
cyl("tower",0.35,0.35,13,105.5,grey); cyl("towertip",0.6,0.05,5,118.5,grey)
for k in range(4):
    a=k*math.pi/2+math.pi/4; bpy.ops.mesh.primitive_cube_add(size=1,location=(math.cos(a)*5.9,math.sin(a)*5.9,6)); f=bpy.context.object
    f.scale=(0.4,5.0,12) if False else (0.3,3.8,12); f.rotation_euler=(0,0,a+math.pi/2); f.data.materials.append(black); parts.append(f)
# plume: emissive noisy cone below the engines, apex downward
bpy.ops.mesh.primitive_cone_add(vertices=40,radius1=1.2,radius2=7.5,depth=130,location=(0,0,-65-2)); pl=bpy.context.object; pl.name="plume"
# cone: radius1 at bottom(-z end), radius2 at top; we want narrow at bottom (tail), wide near engines
pm=bpy.data.materials.new("flame"); pm.use_nodes=True; pn=pm.node_tree.nodes; pk=pm.node_tree.links
for x in list(pn): pn.remove(x)
out=pn.new("ShaderNodeOutputMaterial"); em=pn.new("ShaderNodeEmission"); tcx=pn.new("ShaderNodeTexCoord"); nz=pn.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value=0.35; nz.inputs["Detail"].default_value=6
sep=pn.new("ShaderNodeSeparateXYZ"); ramp=pn.new("ShaderNodeValToRGB"); mathn=pn.new("ShaderNodeMath"); mathn.operation='MULTIPLY'
pk.new(tcx.outputs["Object"],nz.inputs["Vector"]); pk.new(tcx.outputs["Object"],sep.inputs["Vector"])
# brightness falls off along the plume (object z -1..1 local to depth)
gr=pn.new("ShaderNodeMapRange"); gr.inputs[1].default_value=-0.5; gr.inputs[2].default_value=0.5; gr.inputs[3].default_value=0.0; gr.inputs[4].default_value=1.4
pk.new(sep.outputs["Z"],gr.inputs[0]); pk.new(nz.outputs["Fac"],mathn.inputs[0]); pk.new(gr.outputs[0],mathn.inputs[1])
ramp.color_ramp.elements[0].position=0.05; ramp.color_ramp.elements[0].color=(1,0.08,0.0,1); ramp.color_ramp.elements[1].position=1.0; ramp.color_ramp.elements[1].color=(1,0.5,0.12,1)
pk.new(mathn.outputs[0],ramp.inputs["Fac"]); pk.new(ramp.outputs["Color"],em.inputs["Color"]); em.inputs["Strength"].default_value=2.2
tr=pn.new("ShaderNodeBsdfTransparent"); mixn=pn.new("ShaderNodeMixShader"); fm=pn.new("ShaderNodeMath"); fm.operation="MULTIPLY"; fm.use_clamp=True; fm.inputs[1].default_value=2.2; pk.new(mathn.outputs[0],fm.inputs[0]); pk.new(fm.outputs[0],mixn.inputs[0]); pk.new(tr.outputs[0],mixn.inputs[1]); pk.new(em.outputs[0],mixn.inputs[2]); pk.new(mixn.outputs[0],out.inputs["Surface"])
pl.data.materials.append(pm)
# parent everything to an empty
root=bpy.data.objects.new("rocket",None); bpy.context.collection.objects.link(root)
for o in parts+[pl]: o.parent=root
Z0=1750.0
def rz(f): t=(f-1)/FPS; return Z0+ 70*t + 14*t*t
for f in range(1,177,4):
    root.location=(0,0,rz(f)); root.rotation_euler=(0,0,0)
    root.keyframe_insert("location",frame=f); root.keyframe_insert("rotation_euler",frame=f)
# camera
cd=bpy.data.cameras.new("cam"); cd.lens=30; cam=bpy.data.objects.new("cam",cd); bpy.context.collection.objects.link(cam); sc.camera=cam
def camz(f): return rz(f)+60+0.0*f
for f in range(1,177,4):
    t=(f-1)/FPS; sh=(1.0 if f>20 and f<40 else 0)*math.sin(f*2.3)*0.9+(1.0 if 70<f<90 else 0)*math.sin(f*2.9)*0.9
    cam.location=(-150-t*2, 0+t*2, rz(f)-10+sh); cam.rotation_euler=(math.radians(124+sh*0.4-t*0.3),0,math.radians(-90+3+t*0.3))
    cam.keyframe_insert("location",frame=f); cam.keyframe_insert("rotation_euler",frame=f)
# lightning bolts
def bolt(name,p0,p1,seed,jag=5,width=0.5,segs=34):
    random.seed(seed); pts=[]
    for i in range(segs+1):
        u=i/segs; p=p0.lerp(p1,u); d=jag*(1-abs(2*u-1)*0.2)*(0 if i in(0,segs) else 1)
        pts.append(p+Vector((random.uniform(-d,d),random.uniform(-d,d),0)))
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=width; cu.bevel_resolution=2
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p,q in zip(sp.points,pts): p.co=(q.x,q.y,q.z,1)
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob)
    m=mat("bolt"+name,(1,1,1,1),0,0.5,(0.75,0.85,1,1),220); ob.data.materials.append(m); return ob
def vis(ob,frames):
    for f in range(1,177):
        ob.hide_render= f not in frames; ob.keyframe_insert("hide_render",frame=f)
lt=bpy.data.lights.new("flash",'POINT'); lt.energy=0; lo=bpy.data.objects.new("flash",lt); bpy.context.collection.objects.link(lo)
def strike(name,f0,seed,topoffset):
    # from the cloud ceiling, to the capsule tower tip; the bolt follows the rocket's motion per frame group
    obs=[]
    for k in range(5):
        fr=f0+k
        top=Vector((60+k*3,-30,rz(fr)+260)); tip=Vector((0,0,rz(fr)+119+topoffset))
        ob=bolt(f"{name}{k}",top,tip,seed+k); vis(ob,{fr}) if k not in(2,) else vis(ob,{fr}); obs.append(ob)
    for k,(fr,e) in enumerate([(f0,7e7),(f0+1,2e7),(f0+2,0),(f0+3,6e7),(f0+4,1e7),(f0+5,0)]):
        lo.location=(-40,0,rz(max(1,fr))+120); lt.energy=e; lt.keyframe_insert("energy",frame=fr); lo.keyframe_insert("location",frame=fr)
        keyw(fr, 5.0 if e>3e7 else (2.0 if e>0 else 0.9))
    # fix: frame f0+2 has no bolt (flicker)
strike("A",14,11,0); strike("B",70,41,1)
for f in (1,):
    lo.location=(0,0,0); lt.energy=0; lt.keyframe_insert("energy",frame=1)
sc.frame_end=176
os.makedirs(OUT,exist_ok=True)
if PREVIEW:
    sc.cycles.samples=8
    for f in (1,15,16,45,71,150):
        sc.frame_set(f); sc.render.filepath=os.path.join(OUT,"prev%04d.png"%f); bpy.ops.render.render(write_still=True)
else:
    for f in range(F0,F1+1):
        p=os.path.join(OUT,"f%04d.png"%f)
        if os.path.exists(p): continue
        sc.frame_set(f); sc.render.filepath=p; bpy.ops.render.render(write_still=True)
