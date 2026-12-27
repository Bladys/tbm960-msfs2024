import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/porte_pilote/src")
import file_attente, bpy, numpy as np
from mathutils.bvhtree import BVHTree
def arbre(o):
    m=o.data; n=len(m.vertices); X=np.empty(n*3); m.vertices.foreach_get("co",X); X=X.reshape(-1,3); M=np.array(o.matrix_world); X=(X@M[:3,:3].T+M[:3,3])/.0254; X=np.c_[X[:,0],X[:,2],-X[:,1]]
    m.calc_loop_triangles(); t=np.empty(len(m.loop_triangles)*3,int); m.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3); return X,t,BVHTree.FromPolygons(X.tolist(),t.tolist(),all_triangles=True)
for f in sys.argv[sys.argv.index("--")+1:]:
    bpy.ops.wm.open_mainfile(filepath=f); bpy.context.scene.frame_set(0); G=bpy.data.objects["PP_HABILLAGE_GRIS"]; X,t,B=arbre(G); print("FICHIER",f[-40:],flush=True)
    for o in bpy.data.objects:
        if o.type!="MESH" or o.hide_render or o is G or not len(o.data.vertices): continue
        Y,u,C=arbre(o)
        if (Y.max(0)<X.min(0)).any() or (Y.min(0)>X.max(0)).any(): continue
        ov=B.overlap(C)
        if ov:
            q=X[t[[i for i,_ in ov]]].mean(1); a=Y[u[[j for _,j in ov]]].mean(1); k=q[:,2]<-130; print("  CROISE %-26s %4d couples (arriere %d) ; faces de l'autre piece : x %.2f a %.2f, y %.1f a %.1f, a %.1f a %.1f"%(o.name,len(ov),k.sum(),a[:,0].min(),a[:,0].max(),a[:,1].min(),a[:,1].max(),a[:,2].min(),a[:,2].max()),flush=True)
