"""perce.py -- fichier.blend : triangles de mes pieces qui croisent une tole de la peau ou de la porte (percements), avec la position"""
import sys, bpy, numpy as np
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254
def H(o):
    me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); B=np.array(o.matrix_world); v=v.reshape(-1,3)@B[:3,:3].T+B[:3,3]; me.calc_loop_triangles(); t=np.empty(3*len(me.loop_triangles),int); me.loop_triangles.foreach_get("vertices",t); return np.stack([v[:,0],v[:,2],-v[:,1]],1)/IN,t.reshape(-1,3)
O=[o for o in bpy.data.objects if o.type=="MESH"]
P=[o for o in O if o.name.startswith("PEAU_") or o.name in ("PP_PEAU","PC_PEAU_HAUT","ISSUE_PEAU") or "PEAU" in o.name]; M=[o for o in O if o.name.startswith(("VITRE_","ISSUE_"))]
print("toles", [p.name for p in P])
TP=[(p.name,)+H(p) for p in P]; BP={n:BVHTree.FromPolygons(v.tolist(),t.tolist()) for n,v,t in TP}
for o in M:
    v,t=H(o); b=BVHTree.FromPolygons(v.tolist(),t.tolist())
    for n,vp,tp in TP:
        if n==o.name: continue
        ov=b.overlap(BP[n])
        if ov:
            i=sorted({a for a,_ in ov}); j=sorted({c for _,c in ov}); c=v[t[i]].mean(1); print("%-24s x %-14s %4d tri ; x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f"%(o.name,n,len(i),c[:,0].min(),c[:,0].max(),c[:,1].min(),c[:,1].max(),c[:,2].min(),c[:,2].max()))
