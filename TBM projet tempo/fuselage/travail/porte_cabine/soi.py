# faces d'un meme objet qui se croisent : meme morceau (auto-traversee) ou morceaux differents
import bpy, sys, numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; pre=A[1].split(",") if len(A)>1 else ["PC_"]
for o in sorted(bpy.data.objects, key=lambda x:x.name):
    if o.type!="MESH" or not any(o.name.startswith(p) for p in pre): continue
    m=o.data; m.calc_loop_triangles(); V=[tuple(v.co) for v in m.vertices]; T=[tuple(t.vertices) for t in m.loop_triangles]
    # morceaux relies par les sommets
    par=list(range(len(V)))
    def f(x):
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for a,b,c in T: par[f(a)]=f(b); par[f(b)]=f(c)
    comp=[f(t[0]) for t in T]; B=BVHTree.FromPolygons(V,T,epsilon=0.0); S=B.overlap(B); P=np.array(V); H=lambda q:(q[0]/IN,q[2]/IN,-q[1]/IN)
    # position identique = adjacents (sommets dedoubles)
    key={}; K=[key.setdefault(tuple(np.round(p,6)),i) for i,p in enumerate(V)]
    memes=[];autres=0
    for i,j in S:
        if i>=j: continue
        if set(K[v] for v in T[i]) & set(K[v] for v in T[j]): continue
        if comp[i]==comp[j]: memes.append((i,j))
        else: autres+=1
    if memes:
        C=np.array([H(P[list(T[i])].mean(0)) for i,j in memes]); print("%-24s auto %4d  entre morceaux %5d  zone x %.1f..%.1f y %.1f..%.1f a %.1f..%.1f"%(o.name,len(memes),autres,*[v for k in range(3) for v in (C[:,k].min(),C[:,k].max())]))
    elif autres: print("%-24s auto    0  entre morceaux %5d"%(o.name,autres))
