# Rend le modele brut en couleurs sous une camera calee (photo) ou libre, pour le comparer a l'image.
# blender --python rendu.py -- fichier.blend sortie.png cam=wab3 box=x,y,w,h larg=1200 [ech=40] [cache=DEBUTS] [blanc=.72] [soleil=dx,dy,da,force] [ciel=.6]   ou  centre=x,y,a dir=dx,dy,da large=20
import bpy, sys, os, math, json, numpy as np
from mathutils import Matrix, Vector
A=sys.argv[sys.argv.index("--")+1:]; Q=dict(a.split("=",1) for a in A[(1 if "=" in A[1] else 2):]); Q0=Q; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; MOI=W+"/nez3/capot_dehors"; IN=.0254
sys.dont_write_bytecode=True; sys.path.insert(0,os.environ.get("SRC",MOI+"/src"))
from finitions import F
bpy.ops.wm.open_mainfile(filepath=A[0]); S=bpy.context.scene
B=np.array([[1,0,0],[0,0,-1],[0,1,0.0]])        # (x,y,a) -> blender (x,-a,y)
def bl(p): return Vector((B@np.asarray(p,float)*IN).tolist())
blanc=float(Q.get("blanc",.72))
for m in bpy.data.materials:
    n=m.name.split(".")[0]
    if n not in F: continue
    c,r,k=F[n][:3]; c=(blanc,)*3 if n=="capot_ext" else c; m.use_nodes=True; N=m.node_tree; N.nodes.clear(); b=N.nodes.new("ShaderNodeBsdfPrincipled"); o=N.nodes.new("ShaderNodeOutputMaterial"); N.links.new(b.outputs[0],o.inputs[0]); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Roughness"].default_value=r; b.inputs["Metallic"].default_value=k
hid=[x for x in Q.get("cache","").split(",") if x]; seul=[x for x in Q.get("seul","").split(",") if x]
for o in bpy.data.objects:
    if o.type=="LIGHT": o.hide_render=True
    if o.type=="MESH": o.hide_render=any(o.name.startswith(h) for h in hid) or (bool(seul) and not any(o.name.startswith(h) for h in seul))
w=bpy.data.worlds.new("m"); S.world=w; w.use_nodes=True; N=w.node_tree; N.nodes.clear(); tc=N.nodes.new("ShaderNodeTexCoord"); sp=N.nodes.new("ShaderNodeSeparateXYZ"); rp=N.nodes.new("ShaderNodeValToRGB"); bg=N.nodes.new("ShaderNodeBackground"); ou=N.nodes.new("ShaderNodeOutputWorld"); mr=N.nodes.new("ShaderNodeMapRange"); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1
N.links.new(tc.outputs["Generated"],sp.inputs[0]); N.links.new(sp.outputs[2],mr.inputs[0]); N.links.new(mr.outputs[0],rp.inputs[0]); N.links.new(rp.outputs[0],bg.inputs[0]); N.links.new(bg.outputs[0],ou.inputs[0])
e=rp.color_ramp.elements; e[0].position=0; e[0].color=(.10,.095,.085,1); e[1].position=1; e[1].color=(.75,.82,.95,1)
for p,c in ((.47,(.20,.19,.17,1)),(.50,(.45,.46,.46,1)),(.56,(.95,.97,1,1))): q=e.new(p); q.color=c
bg.inputs[1].default_value=float(Q.get("ciel",.75))
so=[float(v) for v in Q.get("soleil",".45,.8,.4,2.2").split(",")]; L=bpy.data.lights.new("s","SUN"); L.energy=so[3]; L.angle=.02; lo=bpy.data.objects.new("s",L); S.collection.objects.link(lo); lo.rotation_mode="QUATERNION"; lo.rotation_quaternion=bl(so[:3]).to_track_quat("Z","Y")
cam=bpy.data.cameras.new("c"); co=bpy.data.objects.new("c",cam); S.collection.objects.link(co); S.camera=co; cam.sensor_fit="HORIZONTAL"; cam.sensor_width=36; cam.clip_start=.01; cam.clip_end=500; larg=int(Q.get("larg",1200))
S.render.engine="CYCLES"; S.cycles.samples=int(Q0.get("ech",32)); S.cycles.use_denoising=True; S.cycles.max_bounces=6
try: S.view_settings.view_transform="Standard"
except Exception: pass
S.render.image_settings.file_format="PNG"; S.render.film_transparent=False
def droit(u,v,WW,HH,f,k):
    a=np.array([(u-WW/2)/f,(v-HH/2)/f]); b=a.copy()
    for _ in range(12): b=a/(1+k*(b@b))
    return (WW/2+f*b[0],HH/2+f*b[1])
def vue(sortie,Q):
    larg=int(Q.get("larg",1200)); S.view_settings.exposure=float(Q.get("expo",0)); hid=[x for x in Q.get("cache","").split(",") if x]; seul=[x for x in Q.get("seul","").split(",") if x]
    for o in bpy.data.objects:
        if o.type=="MESH": o.hide_render=any(o.name.startswith(h) for h in hid) or (bool(seul) and not any(o.name.startswith(h) for h in seul))
    if "cam" in Q:
        from unittest.mock import MagicMock
        C=json.load(open(MOI+"/t/cams.json"))[Q["cam"]]; q,(WW,HH)=np.array(C["q"]),C["taille"]; f=math.exp(q[0])*1000; v=q[1:4]; th=np.linalg.norm(v); k=v/th; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); R=np.eye(3)+math.sin(th)*K+(1-math.cos(th))*K@K
        Rb=np.diag([1,-1,-1.0])@R@B.T; M=np.eye(4); M[:3,:3]=Rb.T; M[:3,3]=np.array(bl(q[4:7])); co.matrix_world=Matrix(M.tolist()); cam.lens=f*36/WW
        x,y,w_,h_=[float(v) for v in Q["box"].split(",")]; K1=q[7]; F_=f; bd=[(x+w_*i/12,y+h_*j/12) for i in range(13) for j in range(13)]; bu=np.array([droit(u,v,WW,HH,F_,K1) for u,v in bd]); json.dump(dict(box=[x,y,w_,h_],und=[*(bu.min(0)-2).tolist(),*(np.ptp(bu,axis=0)+4).tolist()],larg=larg,f=F_,k=K1,taille=[WW,HH]),open(sortie[:-4]+".json","w")); z=larg/w_; x,y=bu.min(0)-2; w_,h_=np.ptp(bu,axis=0)+4; S.render.resolution_x=int(round(WW*z)); S.render.resolution_y=int(round(HH*z)); S.render.resolution_percentage=100; S.render.use_border=True; S.render.use_crop_to_border=True
        S.render.border_min_x=x/WW; S.render.border_max_x=(x+w_)/WW; S.render.border_min_y=1-(y+h_)/HH; S.render.border_max_y=1-y/HH
    else:
        c=np.array([float(v) for v in Q["centre"].split(",")]); d=np.array([float(v) for v in Q["dir"].split(",")]); d/=np.linalg.norm(d); g=float(Q["large"]); D=float(Q.get("dist",6))*g; co.location=bl(c+d*D); co.rotation_mode="QUATERNION"; co.rotation_quaternion=bl(d).to_track_quat("Z","Y"); cam.lens=36*D/g; S.render.resolution_x=larg; S.render.resolution_y=int(larg*float(Q.get("haut",.72))); S.render.resolution_percentage=100; S.render.use_border=False
    S.render.filepath=sortie; bpy.ops.render.render(write_still=True); print("RENDU",sortie,flush=True)
if "liste" in Q0:
    for l in open(Q0["liste"],encoding="utf-8"):
        w=l.split()
        if w and w[0][0]!="#": vue(MOI+"/vues/"+w[0]+".png",dict(x.split("=",1) for x in w[1:]))
else: vue(A[1],Q0)
