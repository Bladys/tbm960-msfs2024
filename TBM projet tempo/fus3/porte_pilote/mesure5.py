import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import numpy as np, os
import file_attente
import pieces_fus_porte_pilote as Q
from pieces_fus_porte_pilote import *; _n=Q._n
np.set_printoptions(precision=3,suppress=True,linewidth=170)
for n in ("PP_PENE_AR","PP_PENE_BAS"):
    v=MV.PENES[n]; t=(rep_pene(n)@[.06,v["y"],v["bout"][1],1])[:3]; s=abs_ex(t); d=float(REL(t[None])[2][0]); M=sur_cadre(s,d); Mi=np.linalg.inv(M); p=doigt(v).T(rep_pene(n)@tra(0,v["y"],0)); V=np.array(p.v); o,y=MV.axe_pene(v); print(n,len(V))
    for f in (0,.1,.2,.3,.4,.5,.7,1): X=F.applique(Mi@F.matrice(o,o+y,v["angle"]*f),V); k=X[:,2]<.30; print("   bascule %.1f"%f,"z min %.3f"%X[:,2].min(),"sous .30 : x %.3f a %.3f ; y %.3f a %.3f"%(X[k,0].min(),X[k,0].max(),X[k,1].min(),X[k,1].max()) if k.any() else "")
p=X_=None
