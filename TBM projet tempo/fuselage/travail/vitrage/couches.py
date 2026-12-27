"""couches.py -- fichier.blend l.json nom taille_y px py [px py...] : toutes les faces traversees sous des pixels d'un rendu de multi.sh (vue sans "pos")"""
import sys, json, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; IN=.0254; v=[x for x in json.load(open(A[1],encoding="utf8")) if x["nom"]==A[2]][0]; bpy.ops.wm.open_mainfile(filepath=A[0]); T_=float(v["taille"]); ra=v.get("ratio",.8)
VB3=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
c=np.array(v["centre"],float); d=np.array(v["dir"],float); d/=np.linalg.norm(d); foc=v.get("focale") or 85.0; dist=v["large"]*foc/36
Dv=Vector(VB3@d); q=Dv.to_track_quat("Z","Y").to_matrix(); R=np.array(q); X=VB3.T@R[:,0]; Y=VB3.T@R[:,1]; pos=c+d*dist
V=[];P=[];N=[]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    me=o.data; n=len(me.vertices); w=np.empty(3*n); me.vertices.foreach_get("co",w); w=w.reshape(-1,3); B=np.array(o.matrix_world); w=(w@B[:3,:3].T+B[:3,3])/IN; w=np.stack([w[:,0],w[:,2],-w[:,1]],1); k=len(V); V+=w.tolist()
    for p in me.polygons: P.append(tuple(i+k for i in p.vertices)); N.append((o.name,o.material_slots[p.material_index].name if o.material_slots else ""))
b=BVHTree.FromPolygons(V,P); W_=T_; H_=T_*ra
for i in range(3,len(A),2):
    px,py=float(A[i]),float(A[i+1]); u=((px+.5)/W_-.5)*v["large"]; t=(.5-(py+.5)/H_)*v["large"]*ra; cible=c+X*u+Y*t; r=cible-pos; r/=np.linalg.norm(r); p=pos.copy(); S=[]
    for _ in range(9):
        h=b.ray_cast(Vector(p),Vector(r),400)
        if h[0] is None: break
        S.append("%s[%s]%s (%.2f %.2f %.2f)"%(N[h[2]][0],N[h[2]][1][:14],"" if np.dot(np.array(h[1]),r)<0 else "*",*h[0])); p=np.array(h[0])+r*1e-4
        if not N[h[2]][0].startswith(("VITRE_PB_G","VITRE_PB_D")) or N[h[2]][0] not in ("VITRE_PB_G","VITRE_PB_D"): break
    print("pixel",px,py,":\n   "+"\n   ".join(S))
