import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_porte as M, pieces6_prise as PR
IN=25.4
for cote,nom in((1,"vitre_porte6"),(-1,"vitre_droite")):
    if cote>0: M.vitre_poignee()
    c=K.C(nom); m=K.ebrasement(nom,12.0,bord_mm=9.0,rangs=11,pas_mm=24,tendre=False); l=c.stations(24); n=len(l); G=m.V.reshape(12,n+1,3)[:, :n]
    s=np.r_[np.zeros((1,n)),np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=2),0)]*IN
    k0=float(c.proche(M._vers_q(12.3,-117.0,cote))[0][0]); d0=K.C("porte_pilote").proche(c.a(l)*[cote,1])[1]
    t=np.gradient(np.unwrap(np.arctan2(*c.tangente(l).T[::-1])),l); print(nom,"L",c.longueur_mm,"coin l",k0)
    for i in np.flatnonzero(abs(l-k0)<130): 
        P=G[:,i]; e=(P[-1]-P[0])*IN; N0=m.N.reshape(12,n+1,3)[0,i]; print(round(l[i]),"larg",round(s[-1,i],1),"prof",round(-e@N0,1),"lat",round(np.sqrt(max(e@e-(e@N0)**2,0)),1),"R",round(1/abs(t[i]) if t[i] else 9e9),"bord porte",round(d0[i],1),"P0",G[0,i].round(2),"P1",G[-1,i].round(2))
