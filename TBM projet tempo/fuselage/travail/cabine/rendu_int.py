# rendus interieurs avec les cameras calees sur les photos p17 (cabine) et hls (poste), ou une camera libre a l'interieur
# blender -b --python rendu_int.py -- fichier.blend sortie.png cam=p17|poste|libre [oeil=x,y,a vers=x,y,a f=700 W=1200 H=800] [cache=NOM,..] [seul=..] [ech=32] [k=1] [etat=cabine:1]
import sys, os, math, json, time
ICI=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.join(ICI,"..","..","src"); sys.path.insert(0,SRC); sys.path.insert(0,ICI)
import file_attente
import bpy, numpy as np
from mathutils import Matrix, Vector
A=sys.argv[sys.argv.index("--")+1:]; BL,OUT=A[0],A[1]; Q=dict(a.split("=",1) for a in A[2:]); IN=.0254
bpy.ops.wm.open_mainfile(filepath=BL); SC=bpy.context.scene; VB=np.array([[1,0,0],[0,0,-1],[0,1,0.]]); P=[o for o in SC.objects if o.type=="MESH" and "os" in o]
if "etat" in Q:
    import mouvement_fus as K
    M=K.etat(**K.lit(Q["etat"]))
    for o in P:
        m=M[o["os"]]; B=np.eye(4); B[:3,:3]=VB@m[:3,:3]@VB.T; B[:3,3]=VB@m[:3,3]*IN; o.matrix_world=Matrix(B.tolist())@o.matrix_world
ch=lambda o,L: any(o.name.startswith(n) or o["os"]==n or o.get("module","")==n for n in L)
for o in P: o.hide_render=("seul" in Q and not ch(o,Q["seul"].split(","))) or ("cache" in Q and ch(o,Q["cache"].split(",")))
def Rk(v,k,t): k=k/np.linalg.norm(k); return v*math.cos(t)+np.cross(k,v)*math.sin(t)+k*(k@v)*(1-math.cos(t))
def camera(p):
    x,y,a,yaw,pit,rol,f=p[:7]; z=np.array([0,0,-1.]); r=np.array([1.,0,0]); u=np.array([0,1.,0]); z,r=Rk(z,u,yaw),Rk(r,u,yaw); k=r.copy(); z,u=Rk(z,k,pit),Rk(u,k,pit); k=z.copy(); r,u=Rk(r,k,rol),Rk(u,k,rol); return np.array([x,y,a]),r,u,z,f
asp=1.0; dx=dy=0.0; c=Q.get("cam","libre")
if c=="p17": o,r,u,z,f=camera(json.load(open(os.path.join(ICI,"cam_p17.json")))); W,H=1524,854
elif c=="n17": g=json.load(open(os.path.join(ICI,"cam_n17.json"))); o,r,u,z=[np.array(g[k_]) for k_ in "oruz"]; f=g["f"]; W,H=1720,980; dx,dy=g["cx"],g["cy"]
elif c=="poste":
    p=json.load(open(os.path.join(ICI,"cam_poste_f.json"))); o,r,u,z,f=camera(p); s=np.array([-1,1,-1.]); r,u,z=r*s,u*s,z*s; W,H=1920,1080; asp=p[10]; f=f*asp; dx,dy=p[7]*100,p[8]*100
elif c=="ae":
    import calae; p=json.load(open(os.path.join(ICI,Q.get("jeu","cam_ae.json")))); o=np.array(p[:3]); z,r,u=calae.rot(*p[3:6]); f=p[6]; W,H=760,980
elif c=="910": o,r,u,z,f=camera(json.load(open(os.path.join(ICI,"cam_910.json")))); W,H=1680,1640; dx,dy=0,1193-820.
else:
    o=np.array([float(v) for v in Q["oeil"].split(",")]); t=np.array([float(v) for v in Q["vers"].split(",")]); z=t-o; z/=np.linalg.norm(z); r=np.cross(z,[0,1.,0]); r/=np.linalg.norm(r); u=np.cross(r,z); W,H=int(Q.get("W",1200)),int(Q.get("H",800)); f=float(Q.get("f",800))
k=float(Q.get("k",1)); cam=bpy.data.objects.new("CI",bpy.data.cameras.new("CI")); SC.collection.objects.link(cam); SC.camera=cam; cam.data.sensor_fit="HORIZONTAL"; cam.data.sensor_width=36; cam.data.lens=f/W*36; cam.data.clip_start=.01; cam.data.shift_x=-dx/W; cam.data.shift_y=dy*asp/W
M=np.eye(4); M[:3,0]=VB@r; M[:3,1]=VB@u; M[:3,2]=-(VB@z); M[:3,3]=VB@o*IN; cam.matrix_world=Matrix(M.tolist())
if np.linalg.det(M[:3,:3])<0: print("REPERE GAUCHE")
SC.render.resolution_x,SC.render.resolution_y=int(W*k),int(H*k); SC.render.resolution_percentage=100; SC.render.pixel_aspect_x=1; SC.render.pixel_aspect_y=asp; SC.render.engine="CYCLES"
try:
    pr=bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type="OPTIX"; pr.get_devices()
    for d in pr.devices: d.use=d.type!="CPU"
    SC.cycles.device="GPU"
except Exception as e: print(e)
SC.cycles.samples=int(Q.get("ech",32)); SC.cycles.use_denoising=True; SC.cycles.max_bounces=8; SC.view_settings.view_transform="AgX"; w=bpy.data.worlds.new("W"); SC.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.9,.95,1,1); w.node_tree.nodes["Background"].inputs[1].default_value=float(Q.get("ciel",1.0))
e0=float(Q.get("lum",6))
for (x,y,a,sx,sa) in ((0,29,-160,.3,.5),(0,28.5,-190,.3,.6),(0,28,-222,.3,.6),(0,26,-133,.4,.3),(0,22,-262,.3,.3)):
    l=bpy.data.objects.new("LI",bpy.data.lights.new("LI","AREA")); SC.collection.objects.link(l); l.data.shape="RECTANGLE"; l.data.size=sx; l.data.size_y=sa; l.data.energy=e0; l.location=(x*IN,-a*IN,y*IN); l.visible_camera=False; l.visible_glossy=False
SC.render.filepath=OUT; verrou=None; t0=time.time(); TR=os.path.join(ICI,"..","..","..","train","travail")
while verrou is None and time.time()-t0<400:
    for i in range(2):
        v=os.path.join(TR,".rendu%d"%i)
        try:
            if os.path.exists(v) and time.time()-os.path.getmtime(v)>240: os.remove(v)
            os.close(os.open(v,os.O_CREAT|os.O_EXCL)); verrou=v; break
        except OSError: pass
    else: time.sleep(1.5)
try: bpy.ops.render.render(write_still=True)
except RuntimeError as e: print("CPU",str(e)[:100]); SC.cycles.device="CPU"; bpy.ops.render.render(write_still=True)
finally:
    if verrou and os.path.exists(verrou): os.remove(verrou)
print("RENDU",OUT)
