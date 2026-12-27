import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_porte as M, pieces6_fente as PF, pieces6_prise as PR
IN=25.4
for nom in("vitre_porte","vitre_droite"):
    c=K.C(nom); L=c.longueur_mm; l=np.arange(0,L,20.); t=c.tangente(l); th=np.degrees(np.unwrap(np.arctan2(t[:,1],t[:,0]))); P=c.p(l)
    G=K.ebrasement(nom,12.0,bord_mm=9.0,rangs=11,pas_mm=24,tendre=False); n=len(c.stations(24)); g=G.V.reshape(12,n+1,3)[:,:n]; ls=c.stations(24)
    j=K.C("porte_pilote").proche(c.a(l))[1] if nom=="vitre_porte" else K.C("avant_d").proche(c.a(l))[1]
    for i in range(len(l)):
        if P[i,1]>13: k=np.argmin(abs(ls-l[i])); q,d=K.vers_carte(g[:,k]); w=c.proche(q)[1]; print(nom[6:],int(l[i]),"cap",round(th[i]),"y,a",P[i,1:].round(1),"w fin",w[-1].round(1),"d fin",np.round(d[-1],1),"chant",j[i].round())
    print(L)
