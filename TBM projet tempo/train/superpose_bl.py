# blender --background --python superpose_bl.py -- <fichier.blend> <vue,vue...> <dossier> [echantillons] [cache=NOM,NOM] : rend le fichier par la camera d'une photo
import bpy, sys, os, json, math
from mathutils import Matrix, Vector
A=sys.argv[sys.argv.index("--")+1:]; BL,VUES,OUT=A[0],A[1].split(","),A[2]; ECH=int(A[3]) if len(A)>3 else 24; CACHE=[x for a in A[4:] if a.startswith("cache=") for x in a[6:].split(",")]
D=os.path.dirname(os.path.abspath(__file__)); cams=json.load(open(D+"/cameras.json")); vues=json.load(open(D+"/vues.json"))
if BL!="-": bpy.ops.wm.open_mainfile(filepath=BL)
SC=bpy.context.scene; IN=.0254; VB=Matrix(((1,0,0),(0,0,-1),(0,1,0)))
for o in bpy.data.objects:
    if any(o.name.startswith(c) or any(k.name==c for k in o.users_collection) for c in CACHE): o.hide_render=True
SC.render.engine="CYCLES"
try:
    pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
    for d in pr.devices: d.use=d.type!="CPU"
    SC.cycles.device="GPU"
except Exception as e: print(e)
SC.cycles.samples=ECH; SC.cycles.use_denoising=True; SC.render.image_settings.file_format="PNG"; SC.view_settings.view_transform="AgX"
cam=bpy.data.objects.new("CAM_PHOTO",bpy.data.cameras.new("CAM_PHOTO")); SC.collection.objects.link(cam); SC.camera=cam
w=SC.world or bpy.data.worlds.new("m"); SC.world=w
l=bpy.data.objects.new("LAMPE_PHOTO",bpy.data.lights.new("LAMPE_PHOTO","AREA")); SC.collection.objects.link(l); l.data.size=1.0
for v in VUES:
    q=vues[v]; c=cams[q["photo"]]; W,H=1172,938; k=q["w"]/W; hpx=H*k; f=c["f"]; cx,cy=c["c"]
    R=Matrix(c["R"]); t=Vector(c["t"]); pos=-(R.transposed()@t); Rb=VB@R.transposed()@Matrix(((1,0,0),(0,-1,0),(0,0,-1))); M=Rb.to_4x4(); M.translation=(VB@pos)*IN
    cam.matrix_world=M; cam.data.sensor_fit="HORIZONTAL"; cam.data.sensor_width=36; cam.data.lens=f/q["w"]*36; cam.data.shift_x=.5-(cx-q["x0"])/q["w"]; cam.data.shift_y=((cy-q["y0"])-hpx/2)/q["w"]; cam.data.clip_start=.01; cam.data.clip_end=200
    d=(pos-Vector((0,-30,-50))).length*IN; l.data.energy=18*d*d if d<3 else 60; l.location=cam.matrix_world.translation+Vector((0,0,.4)) if d<3 else (VB@Vector((60 if pos[0]>0 else -60,-10,-30)))*IN; l.rotation_euler=((VB@Vector((0,-30,-52)))*IN-l.location).to_track_quat("-Z","Y").to_euler()
    SC.render.resolution_x,SC.render.resolution_y=W,H; SC.render.filepath=os.path.join(OUT,"r_%s.png"%v); bpy.ops.render.render(write_still=True); print("RENDU",v)
