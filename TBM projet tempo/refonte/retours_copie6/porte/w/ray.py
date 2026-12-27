import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_porte as M, pieces6_fente as PF, pieces6_prise as PR
IN=25.4; c=M.vitre_poignee(); l=c.stations(24); x=K.C("vitre_porte").proche(c.a(l))[0]; n=len(l); i=int(np.argmin(abs(x-47)))
for b in (9,18,24,30,36,42,48):
    G=K.ebrasement("vitre_porte6",12.0,bord_mm=np.full(n,float(b)),rangs=400,pas_mm=24,tendre=False).V.reshape(401,n+1,3)[:,i]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(G,axis=0),axis=1))]*IN; T=np.gradient(G*IN,s,axis=0); r=1/np.linalg.norm(np.gradient(T,s,axis=0),axis=1); k=np.argmin(r[5:-5])+5; print(b,"R min",r[k].round(1),"a",s[k].round(1),"sur",s[-1].round(1), "R au joint",r[-6].round())
