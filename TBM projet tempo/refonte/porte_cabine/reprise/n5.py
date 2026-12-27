import bpy
from mathutils.bvhtree import BVHTree
bpy.ops.wm.open_mainfile(filepath="../juge/essai/fus1.blend")
def arr(n):
    o=bpy.data.objects[n]; me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); c=c.reshape(-1,3)/.0254; me.calc_loop_triangles(); return np.stack([c[:,0],c[:,2],-c[:,1]],1),[tuple(t.vertices) for t in me.loop_triangles],[me.materials[t.material_index].name for t in me.loop_triangles]
A=arr("PC_CROCHET")
for n in ("PC_GACHES","PC_SEUIL","PC_CONTREMARCHE","PC_POUTRE"):
    B=arr(n); r=BVHTree.FromPolygons(A[0].tolist(),A[1]).overlap(BVHTree.FromPolygons(B[0].tolist(),B[1])); M=np.linalg.inv(P.rep_crochet(P.A_CR[2])[0]); print(n,len(r))
    for i,j in r[:9]:
        c=A[0][list(A[1][i])].mean(0); q=min(P.A_CR,key=lambda v:abs(v-c[2])); M=np.linalg.inv(P.rep_crochet(q)[0]); print("  crochet",q,A[2][i],"local",(M@np.r_[c,1])[:3],B[2][j],"H",B[0][list(B[1][j])].mean(0))
