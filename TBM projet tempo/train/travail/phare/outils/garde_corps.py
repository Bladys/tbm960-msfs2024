# garde de chacune de mes pieces a la fonderie voisine : distance signee aux points echantillonnes sur les faces
import sys
W="C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad"; sys.path.insert(0,W+"/train/src"); sys.dont_write_bytecode=True
import numpy as np, math, cotes_train as K, pieces_train_corps as C, pieces_train_phare as P
f=C.champ_corps(); D=lambda q: np.asarray(f(np.atleast_2d(np.asarray(q,float))))
def points(p,pas=.10):
    v=np.asarray(p.v,float); Q=[v]
    for a in p.f:
        for i in range(1,len(a)-1):
            A,B,C_=v[a[0]],v[a[i]],v[a[i+1]]; n=int(max(np.linalg.norm(B-A),np.linalg.norm(C_-A),np.linalg.norm(C_-B))/pas)
            if n: Q.append(np.array([A+(B-A)*s/(n+1)+(C_-A)*t/(n+1) for s in range(n+2) for t in range(n+2-s)]))
    return np.vstack(Q)
for nom,p in (("CORPS",P.corps().T(P.MC)),("COLLIER",P.collier_phare().T(P.MC)),("BERCEAU",P.berceau().T(P.MC)),("SUPPORT",P.support()),("BOULONS",P.boulons()),("FILS",P.fils())):
    q=points(p); d=D(q); i=d.argmin(); print("%-8s garde mini %+.3f en T %s ; surface a moins de 0 : %.1f %%"%(nom,d[i],np.round(q[i],2),100*(d<0).mean()))
    if nom in ("SUPPORT","BERCEAU","BOULONS","FILS"):
        m=d<-.005; r=q[m]
        if len(r): print("     zone enfoncee : x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f, profondeur maxi %.3f"%(*np.r_[r[:,0].min(),r[:,0].max()],r[:,1].min(),r[:,1].max(),r[:,2].min(),r[:,2].max(),-d.min()))
