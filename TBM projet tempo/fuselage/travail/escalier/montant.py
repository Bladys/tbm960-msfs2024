# relief du montant avant de la porte de cabine (voisins, porte ouverte = objets fixes seulement) : premier obstacle vers le nez
import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/src")
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
T="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fuselage/travail/escalier/"; bpy.ops.wm.open_mainfile(filepath=T+"voisins.blend"); L=[]
print("groupes",sorted({str(o.get("os_") or o.get("groupe") or (o.parent.name if o.parent else "-")) for o in bpy.data.objects if o.type=="MESH"})[:40])
o=[o for o in bpy.data.objects if o.name.startswith("PC_BANDE")]; print([(q.name,dict(q.items()),q.parent.name if q.parent else None) for q in o][:3])
for o in bpy.data.objects:
    if o.type!="MESH": continue
    V=[(q[0]/.0254,q[2]/.0254,-q[1]/.0254) for q in (o.matrix_world@v.co for v in o.data.vertices)]; B=np.array(V) if V else None
    if B is None or B[:,2].min()>-194 or B[:,2].max()<-199 or B[:,0].max()<20: continue
    g=str(o.get("os_") or o.get("groupe") or (o.parent.name if o.parent else "-")); L.append((o.name,g,BVHTree.FromPolygons(V,[tuple(p.vertices) for p in o.data.polygons])))
print(sorted({(n,g) for n,g,_ in L}))
for y in (9.0,2.08,-.05,-1.4,-2.1):
    r=[]
    for x in np.arange(22.6,26.2,.2):
        h=min(((q[3],n) for n,g,t in L if g=="FUSELAGE" for q in [t.ray_cast(Vector((x,y,-198.3)),Vector((0,0,1)),4.)] if q[0] is not None),default=None); r.append("%.1f:%s"%(x,"%.2f %s"%(-198.3+h[0],h[1].replace("PC_","")[:12]) if h else "-"))
    print("MONTANT y %.2f "%y," ".join(r))
