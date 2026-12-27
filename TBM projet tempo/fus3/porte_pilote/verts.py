# apprets verts visibles autour de la baie pilote : rayons depuis plusieurs yeux, porte fermee et ouverte ; verts.py -- <blend>
import sys, os
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/"; A=sys.argv[sys.argv.index("--")+1:]; blend=A[0]; src=W+"fus3/porte_pilote/src"
sys.path.insert(0,src); f=src+"/voir_fus.py"; sys.argv=["x","--",blend,W+"fus3/porte_pilote/vues"]
ns={"__name__":"__main__","__file__":f}; exec(compile(open(f,encoding="utf8").read(),f,"exec"),ns)
import bpy, numpy as np
from mathutils import Vector
from collections import Counter, defaultdict
import cotes_fuselage as F, tolerie as T
k,C=F.trou("pilote"); K=T.Carte(85); lo,hi=C.min(0)-3.0,C.max(0)+3.0; U,V=np.meshgrid(np.arange(lo[0],hi[0],.30),np.arange(lo[1],hi[1],.30),indexing="ij"); Q=np.c_[U.ravel(),V.ravel()]
bl=lambda p:Vector((p[0]*.0254,-p[2]*.0254,p[1]*.0254))
yeux={"pilote":(8.5,20,-141),"copilote":(-8.5,20,-141),"dehors_avant":(70,14,-60),"dehors":(80,8,-128),"dehors_arriere":(70,14,-200),"dehors_bas":(60,-35,-128)}
for etat in ("","pilote:0.5","pilote:1"):
    ns["pose"](ns["K"].lit(etat)); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
    for n,e in yeux.items():
        if etat=="" and n.startswith("dehors"): continue
        cn=Counter(); ou=defaultdict(list)
        for d in (-.05,-1.2,-2.6):
            P=K.point(Q,np.full(len(Q),d))
            for p in P:
                o=bl(e); di=(bl(p)-o); L=di.length; di.normalize(); org=o; reste=L+.25
                for _ in range(4):
                    h,loc,no,idx,ob,mx=sc.ray_cast(dg,org,di,distance=reste)
                    if not h: break
                    me=ob.data; mi=me.polygons[idx].material_index if idx<len(me.polygons) else 0; mat=me.materials[mi].name if len(me.materials)>mi and me.materials[mi] else "?"
                    if "verre" in mat or "glace" in mat or ob.name.startswith("VITRE"): org=loc+di*.0005; reste-=0; continue
                    cn[mat.split(".")[0]]+=1
                    if "primaire" in mat: ou[ob.name].append((loc[0]/.0254,loc[2]/.0254,-loc[1]/.0254))
                    break
        print("ETAT %-10s OEIL %-15s primaire vert : %d rayons sur %d"%(etat or "ferme",n,sum(v for m,v in cn.items() if "primaire" in m),sum(cn.values())), {o:(len(v),np.round(np.mean(v,0),1).tolist()) for o,v in ou.items()})
