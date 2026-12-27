import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, bpy, numpy as np
import cotes_fuselage as F
from mathutils import Vector
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[1])
def pts(o): me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/F.IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1)
O=[o for o in bpy.data.objects if o.type=="MESH"]; B={}
lo=np.array([15,24,-140.]); hi=np.array([26,31,-128.])
for o in O:
    V=pts(o)
    if not len(V) or (V.max(0)<lo).any() or (V.min(0)>hi).any(): continue
    B[o.name]=BVHTree.FromPolygons(V.tolist(),[tuple(p.vertices) for p in o.data.polygons])
print("TOUCHE candidats",sorted(B))
n=np.array([.75,.66,.02]); n/=np.linalg.norm(n); C={}
for a in np.arange(-137.5,-131,.03):
    for s in np.arange(-1.6,1.6,.03):
        p=np.array([21.9,27.6,a])+np.array([.66,-.75,0])*s; best=None
        for k,b in B.items():
            r=b.ray_cast((p+n*4).tolist(),(-n).tolist(),9.)
            if r[0] is not None and (best is None or r[3]<best[0]): best=(r[3],k,tuple(r[0]))
        if best: C.setdefault(best[1],[]).append(best)
print("TOUCHE",{k:len(v) for k,v in C.items()})
for k,v in C.items():
    if not k.startswith(("PEAU","PP_PEAU")): q=np.array([x[2] for x in v]); print("TOUCHE",k,len(v),"min",np.round(q.min(0),2).tolist(),"max",np.round(q.max(0),2).tolist())
