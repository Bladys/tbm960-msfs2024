"""percevp.py -- fichier.blend objet : parties de l'objet vues du poste, par anneau de la section (ou elles percent la garniture)"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; NOM=A[1]
def H(o):
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1),[tuple(p.vertices) for p in me.polygons]
V=[];P=[];N=[];cible=None
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("ETIQUETTE") or o.name in ("VITRE_PILOTE","VITRE_DROITE","VITRE_PB_G","VITRE_PB_D"): continue
    v,p=H(o); k=len(V)
    if o.name==NOM: cible=(v,p,len(P))
    V+=v.tolist(); P+=[tuple(i+k for i in q) for q in p]; N+=[o.name]*len(p)
b=BVHTree.FromPolygons(V,P); v,p,k0=cible; s=1 if v[:,0].mean()>0 else -1
yeux=[Vector((s*x,y,a)) for x,y,a in ((9,24,-145),(0,26,-135),(4,22,-134),(6,24,-125),(-6,24,-131),(12,20,-138),(9,28,-134))]
def fx(i): return (P[i])
R=defaultdict(lambda:[0,0,[]])
nr=int(A[2]) if len(A)>2 else 9
for i,q in enumerate(p):
    x=v[list(q)]; c=[x.mean(0)]+[ (x.mean(0)*.35+w*.65) for w in x]; vu=0
    for z in c:
        for e in yeux:
            d=Vector(z)-e; L=d.length; h=b.ray_cast(e,d.normalized(),L+.05)
            if h[0] is not None and h[2]==k0+i and abs(h[3]-L)<.02: vu+=1; R[i%nr][2].append(z); break
    R[i%nr][0]+=len(c); R[i%nr][1]+=vu
for r in sorted(R):
    n,vu,z=R[r]; z=np.array(z) if z else np.zeros((0,3)); print("anneau %d : %d points, vus du poste %d"%(r,n,vu), (z.min(0).round(1).tolist(),z.max(0).round(1).tolist()) if len(z) else "", z[:: max(1,len(z)//6)].round(1).tolist()[:7])
