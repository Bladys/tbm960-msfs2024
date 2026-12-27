import sansbl, sys, numpy as np
import pieces_fus_porte_pilote as M
C=[(j,g) for j in range(5) for g in (0.,1.)]
d=np.arange(-.30,-1.6,-.01)
for c in (-.30,-.2,-.1,-.05,0,.05):
    r=[]
    for q in C:
        P=np.array([M.K.point(M.bord5([q],np.array([x]),np.array([-.35]),c),np.array([x]))[0] for x in d]); g=M.f_haut(P); k=(g<=0).nonzero()[0]; r.append(round(float(d[k[0]]),2) if len(k) else None)
    print(c,r)
