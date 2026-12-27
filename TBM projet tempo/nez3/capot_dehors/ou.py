import bpy,sys,numpy as np
from mathutils.bvhtree import BVHTree
f=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=f[0]); T={}
def arbre(n):
    if n not in T:
        o=bpy.data.objects[n]; V=[(o.matrix_world@v.co)[:] for v in o.data.vertices]; P=[tuple(p.vertices) for p in o.data.polygons]; T[n]=(BVHTree.FromPolygons(V,P),np.array(V)/.0254,P)
    return T[n]
for ab in f[1:]:
    a,b=ab.split(","); A,B=arbre(a),arbre(b); q=A[0].overlap(B[0])
    if not q: print("OU",ab,"rien"); continue
    c=np.array([A[1][list(A[2][i])].mean(0) for i,j in q]); c=np.c_[c[:,0],c[:,2],-c[:,1]]; vus=np.zeros(len(c),bool)
    print("OU",ab,len(q))
    for k in range(len(c)):
        if vus[k]: continue
        g=np.linalg.norm(c-c[k],axis=1)<2.0; vus|=g; print("OU     x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f  (%d)"%(c[g][:,0].min(),c[g][:,0].max(),c[g][:,1].min(),c[g][:,1].max(),c[g][:,2].min(),c[g][:,2].max(),g.sum()))
