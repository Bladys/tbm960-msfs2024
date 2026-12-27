"""fente.py -- fichier.blend dx dy da : carte de ce que l'on voit, dans la direction donnee, autour du bord avant de la joue de casquette"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; IN=.0254; bpy.ops.wm.open_mainfile(filepath=A[0]); d=np.array([float(t) for t in A[1:4]]); d/=np.linalg.norm(d)
V=[];P=[];N=[]
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE") or o.name in ("VITRE_PILOTE","VITRE_DROITE","VITRE_PB_G","VITRE_PB_D"): continue
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3); B=np.array(o.matrix_world); v=(v@B[:3,:3].T+B[:3,3])/IN; v=np.stack([v[:,0],v[:,2],-v[:,1]],1); k=len(V); V+=v.tolist()
    for p in me.polygons: P.append(tuple(i+k for i in p.vertices)); N.append(o.name)
b=BVHTree.FromPolygons(V,P); c=np.array([22.0,16.0,-110.0]); h=np.array([0,1.0,0]); u=np.cross(h,d); u/=np.linalg.norm(u); w=np.cross(d,u); L={}
G=[]
for j in np.arange(1.6,-1.61,-.08):
    l=""
    for i in np.arange(-1.6,1.61,.05):
        p=c+u*i+w*j+d*30; r=b.ray_cast(Vector(p),Vector(-d),80)
        if r[0] is None: l+="."; continue
        n=N[r[2]]; env=np.dot(np.array(r[1]),d)<0; s={"CABINE_CASQUETTE":"C","VITRE_PB_CADRE_INT":"b","VITRE_PB_JOINT":"j","PEAU_AV_G":"p"}.get(n)
        if s is None: s=L.setdefault(n,chr(ord("1")+len(L)))
        if s=="b": z=np.array(r[0]); s="b"
        l+=s.lower() if False else (s if not env else "*")
    G.append(l)
print("\n".join(G)); print(L)
