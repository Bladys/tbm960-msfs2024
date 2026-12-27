# -*- coding: utf-8 -*-
"""tournant.py : angle entre segments voisins du bord interieur des entourages (contour vu contre le ciel)"""
import numpy as np, haut, bas, porte, conges, noyau
haut.tout(); bas.tout(); porte.tout(); conges.tout()
for no,il,vs in (("COQ_PAROI_D","vitre_d",(3,)),("COQ_PLAFOND","pb",(3,5)),("COQ_PAROI_G","entourage_porte",(1,)),("POR_013","vp",(3,)),):
    n=conges.nap(no,il); 
    for v in vs:
        P=n.f(n.U,np.array([v-1e-3,v]))[:,1]; D=np.diff(P,axis=0); L=np.linalg.norm(D,axis=1); T=D/np.maximum(L,1e-9)[:,None]; a=np.degrees(np.arccos(np.clip((T[1:]*T[:-1]).sum(1),-1,1))); print(il,"V",v,len(n.U),"stations", " ".join("%.2f:%.0f"%(n.U[i+1],a[i]) for i in range(len(a)) if a[i]>6))
