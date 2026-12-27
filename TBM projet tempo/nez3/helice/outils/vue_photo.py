# blender --background --python vue_photo.py -- <blend> <vues.json> : rend le modele depuis les points de vue des photos calees
import sys, os, math, json
sys.dont_write_bytecode=True
import bpy, numpy as np
from mathutils import Vector, Matrix
A=sys.argv[sys.argv.index("--")+1:]; IN=.0254
bpy.ops.wm.open_mainfile(filepath=A[0]); SC=bpy.context.scene; L=json.load(open(A[1]))
VB=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
if len(A)>2:                                          # autre jeu de textures (cone noir)
    for im in bpy.data.images:
        q=os.path.join(A[2],os.path.basename(bpy.path.abspath(im.filepath).replace("\\","/")))
        if os.path.exists(q): im.filepath=q; im.reload(); print("TEXTURE",q)
SC.render.engine="CYCLES"; pr=bpy.context.preferences.addons["cycles"].preferences
for ty in ("OPTIX","CUDA"):
    try:
        pr.compute_device_type=ty; pr.get_devices()
        if any(d.type==ty for d in pr.devices): break
    except Exception: pass
for d in pr.devices: d.use=d.type!="CPU"
SC.cycles.device="GPU"; SC.cycles.use_denoising=True; SC.cycles.max_bounces=8; SC.view_settings.view_transform="AgX"; SC.render.film_transparent=False
for o in [o for o in bpy.data.objects if o.type=="LIGHT"]: bpy.data.objects.remove(o)
w=bpy.data.worlds.new("DEHORS"); SC.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); N=nt.nodes.new
tc=N("ShaderNodeTexCoord"); s=N("ShaderNodeSeparateXYZ"); mr=N("ShaderNodeMapRange"); mr.inputs["From Min"].default_value=-1; r=N("ShaderNodeValToRGB"); bg=N("ShaderNodeBackground"); ow=N("ShaderNodeOutputWorld")
nt.links.new(tc.outputs["Generated"],s.inputs[0]); nt.links.new(s.outputs["Z"],mr.inputs[0]); nt.links.new(mr.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],bg.inputs[0]); nt.links.new(bg.outputs[0],ow.inputs[0])
e=r.color_ramp.elements; e[0].color=(.20,.19,.18,1); e[1].position=1; e[1].color=(.22,.40,.80,1)
for p,c in ((.49,(.30,.285,.27,1)),(.503,(.12,.13,.10,1)),(.515,(.10,.11,.09,1)),(.52,(.75,.82,.92,1)),(.65,(.45,.62,.92,1))):
    k=e.new(p); k.color=c
bg.inputs[1].default_value=1.0
sun=bpy.data.lights.new("S","SUN"); sun.energy=3.2; sun.angle=.01; so=bpy.data.objects.new("S",sun); SC.collection.objects.link(so)
RAC=[(o,o.matrix_world.copy()) for o in bpy.data.objects if o.parent is None and o.type in ("MESH","ARMATURE")]
cam=SC.camera; cam.data.clip_start=.05; cam.data.clip_end=500
for v in L:
    f=90-v["b"]; SC.frame_set(int(math.floor(f)),subframe=f-math.floor(f))
    ph=math.radians(v["tourne"]); R=(VB@Matrix(((math.cos(ph),-math.sin(ph),0),(math.sin(ph),math.cos(ph),0),(0,0,1)))@VB.transposed()).to_4x4()
    for o,m in RAC: o.matrix_world=R@m
    for o in bpy.data.objects:
        if o.type=="MESH": o.hide_render=o["groupe"]=="INTERNE" or o["groupe"] in v.get("sans",[])
    so.rotation_euler=(VB@Vector(v.get("soleil",(.5,.75,.5)))).to_track_quat("Z","Y").to_euler(); sun.energy=v.get("sun",3.2); bg.inputs[1].default_value=v.get("ciel",1.0); SC.view_settings.exposure=v.get("expo",0)
    B=Matrix(v["B"]); n=v["n"]; cam.data.lens=v["f"]/n*36; cam.data.sensor_width=36; cam.data.sensor_fit="HORIZONTAL"
    M=(VB@B.transposed()).to_4x4(); cam.matrix_world=Matrix.Translation(VB@Vector(v["o"])*IN)@M
    x0,y0,x1,y1=v["boite"]; SC.render.resolution_x=SC.render.resolution_y=n; SC.render.resolution_percentage=100; SC.render.use_border=True; SC.render.use_crop_to_border=True
    SC.render.border_min_x,SC.render.border_max_x=x0/n,x1/n; SC.render.border_min_y,SC.render.border_max_y=1-y1/n,1-y0/n
    SC.cycles.samples=v.get("ech",48); SC.render.filepath=v["sortie"]; bpy.ops.render.render(write_still=True); print("RENDU",v["sortie"],flush=True)
