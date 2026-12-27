# bl etiq_v3.py : distance etiquette-garniture (points de tous les triangles) ; mailles pour les mesures sur le vrai maillage
import bpy,numpy as np,pickle; from mathutils import Vector; from mathutils.bvhtree import BVHTree
W="H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/travail_prise/v3/ctl/"; bpy.ops.wm.open_mainfile(filepath=W+"gele_pieces6_porte.blend"); g=bpy.data.objects["PP_GARNITURE_HAUT"]; e=bpy.data.objects["PP_ETIQUETTE_PRISE"]
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,W.split("travail_prise")[0]); import pieces6_prise as PR; PR.decolle(e,g); bpy.ops.wm.save_as_mainfile(filepath=W+"essai_etiq.blend",compress=True)
V=[g.matrix_world@v.co for v in g.data.vertices]; b=BVHTree.FromPolygons(V,[list(p.vertices) for p in g.data.polygons]); r=[]; e.data.calc_loop_triangles(); n0=sum((p.normal for p in e.data.polygons),Vector())
for t in e.data.loop_triangles:
    A=[e.matrix_world@e.data.vertices[i].co for i in t.vertices]
    for i in range(9):
        for j in range(9-i): p=A[0]*(1-(i+j)/8)+A[1]*(i/8)+A[2]*(j/8); q,n,k,d=b.find_nearest(p); r.append(d*1000*(1 if (p-q).dot(n0)>0 else -1))
print("etiquette-garniture mm : mini %.2f mediane %.2f maxi %.2f"%(min(r),np.median(r),max(r)))
g.data.calc_loop_triangles(); H=np.array([[v.x,v.z,-v.y] for v in V])/.0254; pickle.dump(dict(P=H,F=np.array([t.vertices[:] for t in g.data.loop_triangles])),open(W+"haut.pkl","wb"))
