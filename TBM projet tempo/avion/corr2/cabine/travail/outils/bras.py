import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; sys.path.insert(0,A[0]); import mouvement_fus as K
from mathutils.bvhtree import BVHTree
def data(f,n):
    with bpy.data.libraries.load(f) as (a,b): b.objects=[n]
    o=b.objects[0]; m=o.data; m.calc_loop_triangles(); V=np.zeros(3*len(m.vertices)); m.vertices.foreach_get("co",V); V=V.reshape(-1,3); M=np.array(o.matrix_world); V=(V@M[:3,:3].T+M[:3,3])/.0254; V=V[:,[0,2,1]]*[1,1,-1]; T=np.zeros(3*len(m.loop_triangles),int); m.loop_triangles.foreach_get("vertices",T); return V,T.reshape(-1,3),o["os"]
B=data(A[1]+"/mod_porte_pilote.blend","PP_BRAS")
C=data(A[1]+"/mod_cabine.blend","CABINE_PAROIS_POSTE"); b=BVHTree.FromPolygons(C[0].tolist(),C[1].tolist())
print("BRAS"," ".join("%d%%:%d"%(round(e*100),len(BVHTree.FromPolygons((B[0]@(M:=K.etat(pilote=float(e))[B[2]])[:3,:3].T+M[:3,3]).tolist(),B[1].tolist()).overlap(b))) for e in np.linspace(0,1,9)))
