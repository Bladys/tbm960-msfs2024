import sys
A=sys.argv[sys.argv.index("--")+1:]; sys.dont_write_bytecode=True; sys.path.insert(0,A[0])
import file_attente, bpy, numpy as np
import cotes_fuselage as F
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath=A[1])
def pts(o): me=o.data; v=np.empty(3*len(me.vertices)); me.vertices.foreach_get("co",v); v=v.reshape(-1,3)/F.IN; return np.stack([v[:,0],v[:,2],-v[:,1]],1)
B={}
for o in bpy.data.objects:
    if o.type!="MESH" or o.name.startswith("CABINE_SIEGES"): continue
    V=pts(o)
    if len(V) and (V.max(0)>[15,15,-135]).all() and (V.min(0)<[28,27,-122]).all(): B[o.name]=BVHTree.FromPolygons(V.tolist(),[tuple(p.vertices) for p in o.data.polygons])
d=np.array([-1,.12,-.45]); d/=np.linalg.norm(d); h=np.cross([0,1,0],d); h/=np.linalg.norm(h); w=np.cross(d,h); ce=np.array([22.5,21,-128.]); R={}
for x in np.arange(-3,2.01,.1):
    for y in np.arange(-2,2.01,.1):
        o_=ce+h*x+w*y+d*9; best=None
        for k,b in B.items():
            r=b.ray_cast(o_.tolist(),(-d).tolist(),14.)
            if r[0] is not None and (best is None or r[3]<best[0]): best=(r[3],k,tuple(round(c,2) for c in r[0]))
        if best: R.setdefault(best[1],[]).append(best[2])
for k,v in R.items(): v=np.array(v); print("VU",k,len(v),v.min(0).tolist(),v.max(0).tolist())
