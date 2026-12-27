import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); IN=.0254
T={}
for o in bpy.data.objects:
    if o.type=="MESH" and any(o.name.startswith(n) for n in ("PP_BORDS_EMBRASURE","PP_GARNITURE_HAUT","VITRE_PB_MASTIC","VITRE_PB_JOINT","VITRE_PB_GLACE","VITRE_PB")):
        M=np.array(o.matrix_world); V=np.array([v.co for v in o.data.vertices]); V=V@M[:3,:3].T+M[:3,3]; o.data.calc_loop_triangles(); T[o.name]=(np.stack([V[:,0],V[:,2],-V[:,1]],1)/IN,[tuple(t.vertices) for t in o.data.loop_triangles]); print(o.name,o.parent.name if o.parent else None,len(T[o.name][1]))
B={k:BVHTree.FromPolygons([tuple(p) for p in v[0]],v[1]) for k,v in T.items()}
for a in T:
    if a.startswith("PP_"):
        for b in T:
            if b.startswith("VITRE"):
                q=B[a].overlap(B[b])
                if q: c=np.array([T[a][0][list(T[a][1][i])].mean(0) for i,_ in q]); print("croise",a,b,len(q),"de",c.min(0).round(1),"a",c.max(0).round(1))
