# cherche les faces dont une normale de coin s'ecarte beaucoup de la normale geometrique, dans tous les objets du module
import sys, bpy, numpy as np
A=sys.argv[sys.argv.index("--")+1:]; bpy.ops.wm.open_mainfile(filepath=A[0]); lim=float(A[1]) if len(A)>1 else 25
for o in bpy.context.scene.objects:
    if o.type!="MESH" or not (o.name.startswith("SAUMON_") ): continue
    me=o.data; n=len(me.loops)
    if o.name not in ("SAUMON_WINGLET","SAUMON_CADRE","SAUMON_BORD","SAUMON_GLACE","SAUMON_SOMMET"): continue
    cn=np.zeros(3*n); me.corner_normals.foreach_get("vector",cn); cn=cn.reshape(-1,3); M=np.array(o.matrix_world); V=np.zeros(3*len(me.vertices)); me.vertices.foreach_get("co",V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]; H=np.stack([V[:,0],V[:,2],-V[:,1]],1)/.0254; k=0
    for p in me.polygons:
        g=np.array(p.normal); a=[np.degrees(np.arccos(np.clip(g@cn[l],-1,1))) for l in p.loop_indices]
        if max(a)>lim and p.area/.0254**2>1e-5:
            k+=1
            if k<=14: print("FACE",o.name,p.index,"aire %.4f"%(p.area/.0254**2),"ecarts",np.round(a).astype(int).tolist(),"centre",np.round(H[list(p.vertices)].mean(0),2).tolist())
    print("TOTAL",o.name,k,"/",len(me.polygons))
