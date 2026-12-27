import sys; W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; sys.path.insert(0,W+"fus3/porte_pilote/src")
import file_attente, bpy, numpy as np, importlib.util
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import Counter
sp=importlib.util.spec_from_file_location("ppp_neuf8",W+"fus3/porte_pilote/ppp_neuf8.py"); Q=importlib.util.module_from_spec(sp); sys.modules["ppp_neuf8"]=Q; sp.loader.exec_module(Q)
g=[x for x in Q.habillage() if x["nom"]=="PP_HABILLAGE_GRIS"][0]["p"]; GV=np.array(g.v); print("NEUF",len(g.f),"faces",sum(len(f)-2 for f in g.f),"triangles",GV.min(0).round(1),GV.max(0).round(1),flush=True)
bpy.ops.wm.open_mainfile(filepath=sys.argv[-1]); bpy.context.scene.frame_set(0); B=BVHTree.FromPolygons(GV.tolist(),[list(f) for f in g.f])
VV,FF,OO,NN=[GV],[],[],[("PP_HABILLAGE_GRIS","gris")]; 
for f in g.f:
    for i in range(1,len(f)-1): FF.append((f[0],f[i],f[i+1]))
OO=[0]*len(FF); FF=[np.array(FF)]; OO=[np.array(OO)]; b=len(GV)
for o in bpy.data.objects:
    if o.type!="MESH" or o.hide_render: continue
    m=o.data; n=len(m.vertices); X=np.empty(n*3); m.vertices.foreach_get("co",X); X=X.reshape(-1,3); M=np.array(o.matrix_world); X=(X@M[:3,:3].T+M[:3,3])/.0254; X=np.c_[X[:,0],X[:,2],-X[:,1]]
    if not n or X[:,2].max()<-215 or X[:,2].min()>-55: continue
    m.calc_loop_triangles(); nt=len(m.loop_triangles); t=np.empty(nt*3,int); m.loop_triangles.foreach_get("vertices",t); t=t.reshape(-1,3)
    old=o.name=="PP_HABILLAGE_GRIS"; c=BVHTree.FromPolygons(X.tolist(),t.tolist(),all_triangles=True); ov=B.overlap(c)
    if ov and not old:
        ce=np.array([GV[list(g.f[i])].mean(0) for i,_ in ov]); k=(ce[:,2]<-139.5)&(ce[:,0]<23.5)
        if k.any(): print("  croise",o.name,int(k.sum()),ce[k].mean(0).round(1),flush=True)
    if old or o.name.startswith("VITRE_"): continue
    mi=np.empty(nt,int); m.loop_triangles.foreach_get("material_index",mi); noms=[(x.name if x else "?") for x in m.materials] or ["?"]; b0=len(NN); NN+=[(o.name,x) for x in noms]; VV.append(X); FF.append(t+b); OO.append(b0+np.minimum(mi,len(noms)-1)); b+=n
S=BVHTree.FromPolygons(np.concatenate(VV).tolist(),np.concatenate(FF).tolist(),all_triangles=True); OO=np.concatenate(OO)
import cotes_fuselage as F, tolerie as T
k,C=F.trou("pilote"); K=T.Carte(85); lo,hi=C.min(0)-3.0,C.max(0)+3.0; U,V=np.meshgrid(np.arange(lo[0],hi[0],.30),np.arange(lo[1],hi[1],.30),indexing="ij"); q=np.c_[U.ravel(),V.ravel()]; PT=[K.point(q,np.full(len(q),d)) for d in (-.05,-1.2,-2.6)]
for n,e in {"pilote":(8.5,20,-141),"copilote":(-8.5,20,-141)}.items():
    O=Vector(e); c=Counter(); tot=0
    for P in PT:
        for p in P:
            d=Vector(p)-O; L=d.length; h=S.ray_cast(O,d/L,L+.25)
            if h[0] is None: continue
            tot+=1; ob,mt=NN[OO[h[2]]]
            if "primaire" in mt: c[(ob,int(round(h[0][0])),int(2*round(h[0][1]/2)),int(2*round(h[0][2]/2)))]+=1
    print("VERT",n,sum(c.values()),"sur",tot,c.most_common(10),flush=True)
