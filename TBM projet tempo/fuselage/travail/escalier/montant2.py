# profil des pieces FIXES du montant avant : premier obstacle vers le nez, depuis a = -199,5
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/"; bpy.ops.wm.open_mainfile(filepath=T+sys.argv[-1]); L=[]; G={}
for o in bpy.data.objects:
    if o.type!="MESH": continue
    V=[(q[0]/.0254,q[2]/.0254,-q[1]/.0254) for q in (o.matrix_world@v.co for v in o.data.vertices)]
    if not V: continue
    B=np.array(V); g=str(o.get("os"))
    if B[:,2].min()>-193 or B[:,2].max()<-200 or B[:,0].max()<20 or B[:,1].min()>12 or B[:,1].max()<-6: continue
    G.setdefault(g,[]).append(o.name)
    if g=="FUSELAGE": L.append((o.name,BVHTree.FromPolygons(V,[tuple(p.vertices) for p in o.data.polygons])))
for g,n in G.items(): print("GROUPE",g,sorted(n))
for y in (9.6,9.0,8.5,6.0,2.08,-.05,-1.4,-2.1,-4):
    r=[]
    for x in np.arange(22.4,27.41,.2):
        h=min(((q[3],n) for n,t in L for q in [t.ray_cast(Vector((x,y,-199.5)),Vector((0,0,1)),6.)] if q[0] is not None),default=None); r.append("%.1f:%s"%(x,"%.2f %s"%(-199.5+h[0],h[1].replace("PC_","")[:12]) if h else "-"))
    print("FIXE y %.2f "%y," ".join(r))
