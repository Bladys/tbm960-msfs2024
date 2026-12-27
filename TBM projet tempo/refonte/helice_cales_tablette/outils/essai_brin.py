import sys; sys.path[:0]=[r"H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/cales", r"H:/TBM 980/TBM 960/TBM projet tempo/refonte/atelier/commun"]
import os; os.environ["FAMILLE"]="cales"
import types; sys.modules.setdefault("bpy", types.ModuleType("bpy")); sys.modules.setdefault("bmesh", types.ModuleType("bmesh")); m=types.ModuleType("mathutils"); m.__path__=[]; m.Matrix=m.Vector=object; sys.modules.setdefault("mathutils", m)
for n_ in ("geometry","bvhtree","kdtree"):
    g=types.ModuleType("mathutils."+n_); g.tessellate_polygon=g.BVHTree=g.KDTree=None; sys.modules["mathutils."+n_]=g
import numpy as np, cotes_cales as G
import pieces_cales_blocs as P
for cle in ("PR","AV"):
    L=P.pieces.__globals__; A,C,B=G.corde(cle); p=P.brin(C,.4); q=P.brin(A,1.3,"fine",True); print(cle, len(p.f), len(q.f))
    for x in (p,q):
        t=np.array(x.f); uv=np.array(x.uv); v=x.v[t]; a3=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)/2; d=(uv[:,1]-uv[:,0]); e=(uv[:,2]-uv[:,0]); a2=(d[:,0]*e[:,1]-d[:,1]*e[:,0])/2; print("  aire 3D %.1f, UV %.1f, signes %s, rapport %.2f..%.2f"%(a3.sum(), a2.sum(), np.unique(np.sign(a2)), np.percentile(a2/a3,3), np.percentile(a2/a3,97)))
        n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); c=v.mean(1); K=C if x is p else A; j=np.argmin(((c[:,None]-K[None])**2).sum(-1),1); print("  normales sortantes %.3f"%np.mean((n*(c-K[j])).sum(1)>0), "ilots", len(np.unique(np.floor(uv[:,0,0]/100+.2))))
