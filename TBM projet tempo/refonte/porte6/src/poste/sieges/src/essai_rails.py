import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, sans_blender, construire as K, croise as X, essai_voisins as E
K.finitions(); Ra=K.rails(); print([ (n.nom,K.tris(n)) for n in Ra]); T=X.triangles([l for n in Ra for l in n.lots]); print("rails S min",T.min((0,1)).round(1),"max",T.max((0,1)).round(1))
Mq=X.triangles([l for n in K.masques()+K.casque() for l in n.lots])
for c in (1,-1):
    for n in E.noms:
        if n.startswith("sieges"): continue
        V=E.voisin(n,c)
        for q,A in (("rails",T),("masques et casque",Mq if c<0 else Mq)):
            if (V.min((0,1))>A.max((0,1))+1).any() or (V.max((0,1))<A.min((0,1))-1).any(): continue
            k,p=X.croise(A,V); 
            if k or "PLANCHER" in n: print("cote %+d %-18s / %-30s %4d %s  z voisin %s..%s"%(c,q,n,k,p.mean(0).round(1) if k else "",V[...,1].min().round(1),V[...,1].max().round(1)))
v=E.voisin("coque|COQ_PLANCHER",1); h=v[...,1]; n=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); k=n[:,1]>.9; print("dessus du plancher: hauteurs",np.unique(h[k].round(1))[:20])
c=v[k].mean(1); 
for x in (-190,190): print("autour du rail X",x,[ (c_.round(0).tolist()) for c_ in c[np.abs(c[:,0]-x)<40][:6]])
