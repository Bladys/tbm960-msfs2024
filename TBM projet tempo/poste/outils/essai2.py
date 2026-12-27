import croise as K, etats as E, numpy as np
from formes import *
F=K.Fixe(); M0=K.pieces(E.DESSIN)
for c,k in (("G",1),("D",-1)):
    A,B=np.array((k*1.45,29.44,-127.70)),np.array((k*11.5,29.10,-128.55)); u=(B-A)*k; u/=np.linalg.norm(u); M=repere(A,u,(0,-1,0)); T=M0["POSTE_PARE_SOLEIL_"+c]
    for d,g in ((84,.10),(86,.12),(88,.12),(89,.14),(90,.14),(90,.2)):
        R=M@tra(0,0,g*k)@rot("Z",-d)@np.linalg.inv(M); X=T@R[:3,:3].T+R[:3,3]; i,j,P=K.croisements(X,F.T); L=F.L[j]; print(c,d,g,{str(n):(int((L==n).sum()),K.decrit(P[L==n])) for n in np.unique(L) if n not in ("cab663","cab890","cab393","cab424")})
