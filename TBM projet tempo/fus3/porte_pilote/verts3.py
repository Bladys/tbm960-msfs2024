# apprets verts visibles autour de la baie pilote, version courte
import sys, os
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; A=sys.argv[sys.argv.index("--")+1:]; src=W+"fus3/porte_pilote/src"; sys.path.insert(0,src)
import file_attente, bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter, defaultdict
bpy.ops.wm.open_mainfile(filepath=A[0]); SC=bpy.context.scene
import cotes_fuselage as F, tolerie as T
k,C=F.trou("pilote"); K=T.Carte(85); lo,hi=C.min(0)-3.0,C.max(0)+3.0; U,V=np.meshgrid(np.arange(lo[0],hi[0],.30),np.arange(lo[1],hi[1],.30),indexing="ij"); Q=np.c_[U.ravel(),V.ravel()]; PT=[K.point(Q,np.full(len(Q),d)) for d in (-.05,-1.2,-2.6)]
yeux={"pilote":(8.5,20,-141),"copilote":(-8.5,20,-141)}
def scene(ouvert):
    M4=None
    if ouvert:
        import mouvement_fus as MF
    dg=bpy.context.evaluated_depsgraph_get(); VV,FF,OO,NN=[],[],[],[]; b=0
    for o in bpy.data.objects:
        if o.type!="MESH" or o.hide_render: continue
        e=o.evaluated_get(dg); m=e.to_mesh(); n=len(m.vertices)
        if not n: continue
        X=np.empty(n*3); m.vertices.foreach_get("co",X); X=X.reshape(-1,3); M=np.array(e.matrix_world); X=(X@M[:3,:3].T+M[:3,3])/.0254; X=np.c_[X[:,0],X[:,2],-X[:,1]]
        if X[:,2].max()<-215 or X[:,2].min()>-55: e.to_mesh_clear(); continue
        m.calc_loop_triangles(); nt=len(m.loop_triangles); t=np.empty(nt*3,int); m.loop_triangles.foreach_get("vertices",t); mi=np.empty(nt,int); m.loop_triangles.foreach_get("material_index",mi); noms=[(x.name if x else "?") for x in o.data.materials] or ["?"]
        if all("verre" in x or "glace" in x for x in noms) or (o.name.startswith("VITRE_") and o.name.count("_")==1): e.to_mesh_clear(); continue
        b0=len(NN); NN+= [(o.name,x) for x in noms]; VV.append(X); FF.append(t.reshape(-1,3)+b); OO.append(b0+np.minimum(mi,len(noms)-1)); b+=n; e.to_mesh_clear()
    return BVHTree.FromPolygons(np.concatenate(VV).tolist(),np.concatenate(FF).tolist(),all_triangles=True),np.concatenate(OO),NN
for fr in [int(x) for x in A[1].split(",")]:
    SC.frame_set(fr); B,OO,NN=scene(False)
    for n,e in yeux.items():
        cn=Counter(); ou=defaultdict(list); O=Vector(e)
        for P in PT:
            for p in P:
                d=Vector(p)-O; L=d.length; h=B.ray_cast(O,d/L,L+.25)
                if h[0] is None: continue
                ob,mt=NN[OO[h[2]]]; cn[mt]+=1
                if "primaire" in mt: ou[ob].append(tuple(h[0]))
        print("IMAGE",fr,n,"primaire vert :",sum(v for m,v in cn.items() if "primaire" in m),"rayons sur",sum(cn.values()),{o:(len(v),np.round(np.mean(v,0),1).tolist()) for o,v in ou.items()},flush=True)
        for o,v in ou.items():
            c=Counter((int(round(q[0])),int(2*round(q[1]/2)),int(2*round(q[2]/2))) for q in v); print("      ",o,c.most_common(22),flush=True)
