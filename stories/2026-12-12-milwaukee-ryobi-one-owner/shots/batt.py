# Blender: a red battery pack slides toward a green tool's battery port and does not fit (twice).
# usage: python3 batt.py OUTDIR START END   (1 Blender unit = 1 cm)
import bpy, sys, math, os, random
OUT=sys.argv[1]; F0=int(sys.argv[2]); F1=int(sys.argv[3])
HDRI=os.path.expanduser("~/.cache/shot_assets/ph/brown_photostudio_05_2k.hdr")
CONC=os.path.expanduser("~/.cache/shot_assets/ph/concrete_floor_01_diff.jpg")
FPS=24
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'
sc.cycles.samples=10; sc.cycles.use_denoising=True
sc.render.resolution_x=1080; sc.render.resolution_y=1920; sc.render.resolution_percentage=50
sc.render.fps=FPS; sc.frame_start=1; sc.frame_end=150
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.file_format='PNG'
def mat(name,col,met=0.0,rough=0.4,img=None,scale=0.08):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n["Principled BSDF"]
    b.inputs["Metallic"].default_value=met; b.inputs["Roughness"].default_value=rough
    if img:
        t=n.new("ShaderNodeTexImage"); t.image=bpy.data.images.load(img); l.new(t.outputs["Color"],b.inputs["Base Color"])
        tc=n.new("ShaderNodeTexCoord"); mp=n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(scale,scale,scale)
        l.new(tc.outputs["Object"],mp.inputs["Vector"]); l.new(mp.outputs["Vector"],t.inputs["Vector"]); t.projection='BOX'; t.projection_blend=0.2
    else: b.inputs["Base Color"].default_value=col
    return m
w=bpy.data.worlds.new("W"); sc.world=w; w.use_nodes=True; wn=w.node_tree.nodes
e=wn.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(HDRI)
wn["Background"].inputs["Strength"].default_value=0.9
w.node_tree.links.new(e.outputs["Color"],wn["Background"].inputs["Color"])
def box(name,size,loc,m,bev=0.25):
    bpy.ops.mesh.primitive_cube_add(); o=bpy.context.object; o.name=name; o.scale=(size[0]/2,size[1]/2,size[2]/2); o.location=loc
    bpy.ops.object.transform_apply(scale=True)
    b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=3
    o.data.materials.append(m)
    for p in o.data.polygons: p.use_smooth=True
    return o
# floor
fl=box("floor",(400,400,2),(0,0,-1),mat("conc",None,0,0.85,img=CONC,scale=0.05),bev=0.01)
RED=mat("red",(0.62,0.04,0.05,1),0,0.32); GRN=mat("grn",(0.38,0.62,0.06,1),0,0.35); BLK=mat("blk",(0.02,0.02,0.02,1),0,0.7); STL=mat("stl",(0.6,0.6,0.62,1),1,0.35); DK=mat("dk",(0.005,0.005,0.005,1),0,0.9)
# tool foot (right), port faces -x. Foot body 16 x 12 x 7
foot=box("foot",(16,12,7),(8.0,0,3.5),GRN,0.7)
box("footbase",(18,13,1.2),(8.0,0,0.6),BLK,0.3)
box("port_dark",(0.6,6.0,3.2),(-0.05,0,3.6),DK,0.05)       # the opening, slot 6 wide x 3.2 tall
box("rail_l",(1.0,0.5,3.0),(0.3,3.0,3.6),STL,0.08); box("rail_r",(1.0,0.5,3.0),(0.3,-3.0,3.6),STL,0.08)
# a small part of the drill body above it
box("neck",(7,7,9),(11.0,0,10.5),GRN,1.0); box("grip",(6,5.5,16),(12.5,0,22),BLK,1.2)
# battery pack (left), tongue faces +x. Tongue is wider than the port.
bat=box("bat",(10,12.5,8),(-7.0,0,4.4),RED,0.8)
parts=[bat,box("tongue",(3,8.2,4.6),(-0.6,0,3.6),RED,0.5),box("cap",(7.0,12.7,1.6),(-8.6,0,8.2),BLK,0.5),
 box("c1",(1,1.2,2.0),(0.5,-1.6,5.3),STL,0.1),box("c2",(1,1.2,2.0),(0.5,1.6,5.3),STL,0.1)]
bpy.ops.object.select_all(action='DESELECT')
for p in parts: p.select_set(True)
bpy.context.view_layer.objects.active=bat; bpy.ops.object.join(); bat=bpy.context.object
# lights
bpy.ops.object.light_add(type='AREA',location=(-25,-30,45)); L=bpy.context.object; L.data.energy=9000; L.data.size=40; L.rotation_euler=(0.8,0,-0.6)
# camera
bpy.ops.object.camera_add(); cam=bpy.context.object; sc.camera=cam; cam.data.lens=30
tgt=bpy.data.objects.new("t",None); sc.collection.objects.link(tgt)
cam.constraints.new('TRACK_TO').target=tgt; cam.constraints[0].track_axis='TRACK_NEGATIVE_Z'; cam.constraints[0].up_axis='UP_Y'
def ease(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*x
# battery x(t): approach, bump at the port, rebound, rotate try, bump, rebound
KEYS=[(0,-22),(0.9,-22),(1.6,-7.9),(1.72,-10),(2.2,-13),(2.9,-13),(3.5,-7.9),(3.62,-10),(4.1,-15),(6.5,-15)]
ROT=[(0,0),(1.7,0),(2.3,0.35),(2.9,0.35),(3.6,0),(4.1,0.1),(6.5,0.1)]
def interp(K,t):
    for (a,va),(b,vb) in zip(K,K[1:]):
        if t<=b: return lerp(va,vb,ease((t-a)/(b-a)) if b-a>0.3 else (t-a)/(b-a))
    return K[-1][1]
random.seed(4)
for f in range(F0,F1+1):
    t=(f-1)/FPS; sc.frame_set(f)
    x=interp(KEYS,t)
    bat.location=(x,0,4.4); bat.rotation_euler=(0,0,interp(ROT,t))
    sh=0
    for it in (1.6,3.5):
        if it<=t<it+0.5: sh=math.exp(-(t-it)*9)*1.0*math.sin((t-it)*70)
    az=lerp(-0.9,-0.5,ease(t/6.0)); r=lerp(58,46,ease(t/6.0))
    cam.location=(2+r*math.sin(az)+sh*0.3,-r*math.cos(az)*0.95,lerp(9,15,ease(t/6.0))+sh*0.5)
    tgt.location=(-4,0,6.0)
    sc.render.filepath=os.path.join(OUT,"f%04d.png"%f)
    if os.path.exists(sc.render.filepath): continue
    bpy.ops.render.render(write_still=True)
