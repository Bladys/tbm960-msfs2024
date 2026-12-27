"""hauteur reelle de la peau maillee au droit de mes vis : hauteur.py fichier.blend  -> ecart de la peau au-dessus de S, le long de la normale"""
import sys, bpy, numpy as np, math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/"; sys.path[:0]=[W+"src"]
bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def H(o):
    me=o.data; n=len(me.vertices); v=np.empty(3*n); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1), [tuple(p.vertices) for p in me.polygons]
B=[]
for o in bpy.data.objects:
    if o.type=="MESH" and (o.name.startswith("PEAU_") or o.name in("VITRE_PB_COUVRE_JOINT",) or (o.name.startswith("PP_PEAU"))) and "VIS" not in o.name:
        V,F_=H(o); B.append((o.name,BVHTree.FromPolygons(V.tolist(),F_)))
for nom in ("VITRE_PB_VIS","VITRE_DROITE_VIS","VITRE_PILOTE_VIS"):
    o=bpy.data.objects.get(nom)
    if not o: continue
    V,F_=H(o); n=len(V)//16; R=[]; assert len(V)%16==0,len(V)
    for i in range(n):
        q=V[i*16:(i+1)*16]; c=q[15]; r=q[:7]; ce=r.mean(0); N=np.cross(r[2]-r[0],r[5]-r[0]); N/=np.linalg.norm(N); N=N if (c-ce)@N>0 else -N; z0=float((c-ce)@N); best=None
        for m,b in B:
            h=b.ray_cast(Vector(c+N*1.0),Vector(-N),2.0)
            if h[0] is not None and (best is None or h[3]<best[0]): best=(h[3],m)
        R.append((1.0-best[0] if best else None, z0, best[1] if best else "-", ce))
    h=np.array([x[0] if x[0] is not None else -9 for x in R]); h=np.r_[h,-7.9]; print(nom,n,"vis ; centre d'empreinte au-dessus du plan du bord %.3f ; peau au-dessus du centre d'empreinte : max %.4f, min %.4f ; cachees %d ; sans peau %d"%(R[0][1],h[h>-8].max(),h[h>-8].min(),(h>0).sum(),(h<-8).sum()))
    for x in R:
        if x[0] is not None and x[0]>-.002: print("   (%.1f %.1f %.1f) peau %.4f %s"%(*x[3],x[0],x[2]))
