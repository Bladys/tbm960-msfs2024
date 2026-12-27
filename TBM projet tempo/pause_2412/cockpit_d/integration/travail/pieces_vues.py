# -*- coding: utf-8 -*-
"""quelles pieces (morceaux) de l'ancien fuselage se voient des places de l'equipage, une par une : un numero par morceau"""
import os,sys,time; ICI=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); sys.path[:0]=[ICI+"/../outils",ICI+"/../../socle"]
import numpy as np, croquis as C
from morceaux import groupes
t0=time.time(); A=C.charge(["FUSELAGE"],set()); B=C.charge(["COCKPIT"],set()); L=[]; nom=[]
for a in A:
    V=a[2]
    if a[0] not in ("FUSELAGE_MESH","PORTE_PILOTE_MESH","CABINE_MESH") or a[1] in ("TBM960_ETIQUETTES",) and 0: L.append(a); nom.append((a[0],a[1],-1,len(V),V.reshape(-1,3).min(0),V.reshape(-1,3).max(0))); continue
    X=V.reshape(-1,3); u,inv=np.unique(np.round(X,4),axis=0,return_inverse=True); T=inv.reshape(-1,3); g=groupes(u,T)
    lo=np.full((g.max()+1,3),1e9); hi=-lo; np.minimum.at(lo,g,V.min(1)); np.maximum.at(hi,g,V.max(1)); pr=(hi[:,2]>-154)&(lo[:,2]<-100)
    r=~pr[g]
    if r.any(): L.append((a[0],a[1],V[r],a[3][r])+a[4:]); nom.append((a[0],a[1],-1,int(r.sum()),V[r].reshape(-1,3).min(0),V[r].reshape(-1,3).max(0)))
    for c in np.nonzero(pr)[0]: s=g==c; L.append((a[0],a[1],V[s],a[3][s])+a[4:]); nom.append((a[0],a[1],int(c),int(s.sum()),lo[c],hi[c]))
k=len(L); print(k,"morceaux ;",len(B),"primitives neuves ; %.0f s"%(time.time()-t0)); S={}
for no,o in {"pilote":(12.6,22.3,-142.5),"copilote":(-12.6,22.3,-142.5),"milieu":(0,21,-128),"penche":(8.0,18.0,-130.0)}.items():
    for ax,d in {"gauche":(1,.001,0),"nez":(0,0,1),"haut":(0,1,.001),"arriere":(0,0,-1),"droite":(-1,.001,0),"bas":(0,-1,.001)}.items():
        o=np.array(o,float); n=360; Q,Z,_=C.tire(L+B,o,o+np.array(d,float),1.0,n,n,None)
        for q,c in zip(*np.unique(Q[(Q>=0)&(Q<k)],return_counts=True)): S.setdefault(int(q),{})[no+" "+ax]=int(c)
    print("%s : %.0f s"%(no,time.time()-t0),flush=True)
for q,v in sorted(S.items(),key=lambda e:-sum(e[1].values())):
    x=nom[q]
    if x[5][2]<-152.5: continue
    print("%5d px %-18s %-20s groupe %5d %5d tri %s..%s  %s"%(sum(v.values()),x[0],x[1],x[2],x[3],x[4].round(1).tolist(),x[5].round(1).tolist(),v))
