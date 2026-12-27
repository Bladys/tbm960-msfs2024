import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; sys.path.insert(0,A[0]); import mouvement_fus as K
from mathutils.bvhtree import BVHTree
IN=.0254
def data(n):
    o=bpy.data.objects[n]; m=o.data; m.calc_loop_triangles(); V=np.zeros(3*len(m.vertices)); m.vertices.foreach_get("co",V); V=V.reshape(-1,3); M=np.array(o.matrix_world); V=(V@M[:3,:3].T+M[:3,3])/IN; V=V[:,[0,2,1]]*[1,1,-1]; T=np.zeros(3*len(m.loop_triangles),int); m.loop_triangles.foreach_get("vertices",T); return V,T.reshape(-1,3)
for f in A[1:]:
    bpy.ops.wm.open_mainfile(filepath=f); R,C=data("ISSUE_REBORD"),data("ISSUE_CADRE"); b=BVHTree.FromPolygons(C[0].tolist(),C[1].tolist()); L=[]
    for e in np.arange(.40,.66,.02):
        M=K.etat(issue=float(e))["ISSUE"]; V=R[0]@M[:3,:3].T+M[:3,3]; L.append("%d%%:%d"%(round(e*100),len(BVHTree.FromPolygons(V.tolist(),R[1].tolist()).overlap(b))))
    print("ISSUE",f.split("/")[-1]," ".join(L))
