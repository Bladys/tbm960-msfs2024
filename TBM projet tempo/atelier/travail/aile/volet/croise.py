# -*- coding: utf-8 -*-
"""vraies intersections de surfaces (triangle contre triangle) entre les pieces du volet et les autres, pour plusieurs positions : sans faux positif sur les nappes ouvertes. croise.py -- fichier.blend"""
import sys; sys.dont_write_bytecode=True; sys.path[:0]=["C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/commun","C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/atelier/aile"]
import chemin, famille as FA, file_attente, bpy, numpy as np, mouvement as K
from mathutils.bvhtree import BVHTree
f=sys.argv[sys.argv.index("--")+1]; bpy.ops.wm.open_mainfile(filepath=f); IN=.0254
O=[o for o in bpy.context.scene.objects if o.type=="MESH" and "os" in o and o.get("cote","") in ("","g")]; D={}
for o in O:
    me=o.data; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",c); B=np.array(o.matrix_world); c=c.reshape(-1,3)@B[:3,:3].T+B[:3,3]; me.calc_loop_triangles(); t=np.zeros(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); D[o.name]=(np.stack([c[:,0],c[:,2],-c[:,1]],1)/IN,t.reshape(-1,3),o["os"])
V=[n for n in D if n.startswith("VOLET_")]; R={}
for v in (0,.02,.05,.1,.2,.294,.45,.6,.8,1.):
    M=K.etat(volet=v); X={}
    for n,(P,t,g) in D.items():
        if g in K.CHAINES: continue
        m=M[g]; X[n]=P@m[:3,:3].T+m[:3,3]
    lo={n:x.min(0) for n,x in X.items() if len(x)}; hi={n:x.max(0) for n,x in X.items() if len(x)}; T={}
    def arbre(n):
        if n not in T: T[n]=BVHTree.FromPolygons(X[n].tolist(),D[n][1].tolist())
        return T[n]
    for a in V:
        for b in X:
            if b.startswith("VOLET_") or D[b][2]==D[a][2] or not len(X[b]): continue
            if (lo[a]>hi[b]).any() or (lo[b]>hi[a]).any(): continue
            q=arbre(a).overlap(arbre(b))
            if q:
                c=X[a][D[a][1][[i for i,_ in q]]].mean(1); r=R.setdefault((a,b),[]); r.append((v,len(q),c.mean(0).round(1).tolist(),(c.max(0)-c.min(0)).round(1).tolist()))
for k,r in sorted(R.items(),key=lambda z:-sum(x[1] for x in z[1])): print("CROISE %-20s %-30s"%k," ; ".join("%.2f: %d tri en %s etendue %s"%x for x in r))
print("TOTAL %d couples"%len(R))
