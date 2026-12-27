"""flotte.py fichier.blend : bord de tete de chaque vis compare a la tole (ou au couvre-joint) : au-dessus = la vis flotte"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def H(o):
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1),[tuple(p.vertices) for p in me.polygons]
V=[];P=[]
for o in bpy.data.objects:
    if o.type=="MESH" and ("PEAU" in o.name or o.name=="VITRE_PB_COUVRE_JOINT") and "VIS" not in o.name: v,p=H(o); k=len(V); V+=v.tolist(); P+=[tuple(i+k for i in q) for q in p]
b=BVHTree.FromPolygons(V,P)
for nom in ("VITRE_PB_VIS","VITRE_DROITE_VIS","VITRE_PILOTE_VIS"):
    v,_=H(bpy.data.objects[nom]); n=len(v)//16; R=[]
    for i in range(n):
        q=v[i*16:(i+1)*16]; r=q[:7]; ce=r.mean(0); N=np.cross(r[2]-r[0],r[5]-r[0]); N/=np.linalg.norm(N); N=N if (q[15]-ce)@N>0 else -N; g=[]
        for x in r:
            h=b.ray_cast(Vector(x+N*.5),Vector(-N),1.0); g.append(9 if h[0] is None else h[3]-.5)      # >0 : le bord est au-dessus de la tole
        R.append((max(g),min(g),ce))
    m=np.array([x[0] for x in R]); print(nom,n,"bord au-dessus de la tole : max %.4f ; vis dont un point du bord depasse de plus de .001 : %d ; de plus de .004 : %d"%(m.max(),(m>.001).sum(),(m>.004).sum()))
    for x in sorted(R,key=lambda t:-t[0])[:12]: print("    (%.2f %.2f %.2f) max %.4f min %.4f"%(*x[2],x[0],x[1]))
