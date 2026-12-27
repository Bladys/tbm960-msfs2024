# aretes ouvertes des panneaux (face exterieure + face interieure reunies)
import bpy, sys, numpy as np
from collections import Counter
A=sys.argv[sys.argv.index("--")+1:]; IN=.0254
for f in A:
    bpy.ops.wm.open_mainfile(filepath=f); print("FERM ==",f[-40:])
    for n in ("CAPOT_AV_SUP","CAPOT_AV_INF","CAPOT_INF","PORTE_G","PORTE_D","BANDE_CENTRALE","VIROLE_AR","ECHAPPEMENT_G","ECHAPPEMENT_D","LEVRE_POLIE"):
        V={}; C=Counter(); W=[]; nf=0
        for m in (n,n+"_INT"):
            o=bpy.data.objects.get(m)
            if o is None or o.type!="MESH": continue
            me=o.data; M=o.matrix_world; ix=[]
            for v in me.vertices:
                c=M@v.co; k=(round(c.x/IN,3),round(c.z/IN,3),round(-3.85+c.y/IN,3)); 
                if k not in V: V[k]=len(V); W.append(k)
                ix.append(V[k])
            for p in me.polygons:
                g=[ix[i] for i in p.vertices]; g=[x for i,x in enumerate(g) if x!=g[i-1]]; nf+=1
                for a,b in zip(g,g[1:]+g[:1]): C[(min(a,b),max(a,b))]+=1
        k=[e for e,q in C.items() if q==1]; L=sum(np.linalg.norm(np.subtract(W[a],W[b])) for a,b in k); print("FERM %-16s faces %6d aretes ouvertes %4d longueur %7.2f"%(n,nf,len(k),L),[tuple(np.round((np.array(W[a])+W[b])/2,1)) for a,b in k[:4]])
    # croisements : mes pieces contre toutes les autres
    from mathutils.bvhtree import BVHTree
    T={}
    for o in bpy.data.objects:
        if o.type=="MESH" and len(o.data.polygons): T[o.name]=(BVHTree.FromPolygons([(o.matrix_world@v.co)[:] for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]),np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]))
    B={n:(t[1].min(0),t[1].max(0)) for n,t in T.items()}
    for a in ("ECHAPPEMENT_G","ECHAPPEMENT_D","LAMES_ECOPES","CAPOT_AV_INF","CAPOT_AV_INF_INT","CAPOT_AV_SUP","CAPOT_AV_SUP_INT","CAPOT_INF","CAPOT_INF_INT","PORTE_G","COL_PRISE","DRAINS","VOLETS_SEPARATEUR"):
        if a not in T: continue
        L=[]
        for b in T:
            if b==a or (B[a][1]<B[b][0]).any() or (B[b][1]<B[a][0]).any(): continue
            q=T[a][0].overlap(T[b][0])
            if q: L.append("%s:%d"%(b,len(q)))
        print("CROIS",a,"|"," ".join(sorted(L)))
