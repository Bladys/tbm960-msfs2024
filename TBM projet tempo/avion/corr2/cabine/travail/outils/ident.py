# blender : nomme ce que traverse un rayon oeil -> cible (objet, matiere, sens de la face)
import sys, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); IN=.0254; S=[]
for o in bpy.context.scene.objects:
    if o.type!="MESH": continue
    m=o.data; m.calc_loop_triangles(); V=np.zeros(3*len(m.vertices)); m.vertices.foreach_get("co",V); V=V.reshape(-1,3); M=np.array(o.matrix_world); V=(V@M[:3,:3].T+M[:3,3])/IN; V=V[:,[0,2,1]]*[1,1,-1]; T=np.zeros(3*len(m.loop_triangles),int); m.loop_triangles.foreach_get("vertices",T); T=T.reshape(-1,3); mi=np.zeros(len(m.loop_triangles),int); m.loop_triangles.foreach_get("material_index",mi)
    S.append((o.name,BVHTree.FromPolygons(V.tolist(),T.tolist()),V,T,[x.name if x else "" for x in m.materials],mi))
for spec in A[1:]:
    e,c=[np.array([float(v) for v in q.split(",")]) for q in spec.split("/")]; d=(c-e)/np.linalg.norm(c-e); L=[]; D=np.linalg.norm(c-e)
    for nom,b,V,T,ms,mi in S:
        t=0.0
        while True:
            p,n,j,q=b.ray_cast(Vector((e+d*(t+1e-4)).tolist()),Vector(d.tolist()),D+12-t)
            if p is None: break
            t=float((np.array(p)-e)@d); a,b_,c_=V[T[j]]; nn=np.cross(b_-a,c_-a); L.append((t,nom,ms[mi[j]] if ms else "","face" if nn@d<0 else "DOS"))
    L.sort(key=lambda x:x[0]); print("RAYON",spec); [print("   %7.2f %-28s %-20s %s  %s"%(t,n,m,s,np.round(e+d*t,2))) for t,n,m,s in L[:9]]
