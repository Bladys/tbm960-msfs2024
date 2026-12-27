import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/porte_pilote/src")
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mouvement_fus as K
import mouv_fus_porte_pilote as MV
MV_=MV
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); bpy.context.scene.frame_set(0)
def pose_(v):
    return K.etat(pilote=v)
    for n in ("poses","pose","matrices"):
        if hasattr(K,n): return getattr(K,n)(e)
def lis(n):
    o=bpy.data.objects[n]; m=o.data; X=np.array([o.matrix_world@v.co for v in m.vertices])/.0254; X=np.c_[X[:,0],X[:,2],-X[:,1]]; m.calc_loop_triangles(); return X,np.array([t.vertices[:] for t in m.loop_triangles])
X,t=lis("PP_CORDON"); Y,u=lis("PP_HABILLAGE_GRIS"); C=BVHTree.FromPolygons(Y.tolist(),u.tolist(),all_triangles=True)
for v in (0,.2,.3,.45,.6,.8,1):
    M=np.asarray(pose_(v)["PP_CORDON"]) if v else np.eye(4); Z=X@M[:3,:3].T+M[:3,3]; B=BVHTree.FromPolygons(Z.tolist(),t.tolist(),all_triangles=True); ov=B.overlap(C); q=Z[t[[i for i,_ in ov]]].mean(1) if ov else None
    print("CORDON t %.2f : %d couples"%(v,len(ov)),"" if q is None else "x %.2f a %.2f y %.2f a %.2f a %.2f a %.2f"%(q[:,0].min(),q[:,0].max(),q[:,1].min(),q[:,1].max(),q[:,2].min(),q[:,2].max()),flush=True)

# profondeur : distance des sommets du cordon a la surface de l'habillage, du mauvais cote, porte fermee
D=[]
for p in X:
    h=C.find_nearest(Vector(p))
    if h[0] is not None and h[3]<.3 and (Vector(p)-h[0]).dot(h[1])<0: D.append((h[3],p.round(2).tolist()))
D.sort(reverse=True); print("CORDON ferme, sommets derriere une face de l'habillage :",len(D),D[:4])
