import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import numpy as np, os
import file_attente
import pieces_fus_porte_pilote as Q
from pieces_fus_porte_pilote import *; _n=Q._n
np.set_printoptions(precision=3,suppress=True)
for n in ("PP_PENE_AR","PP_PENE_BAS"):
    v=MV.PENES[n]; t=(rep_pene(n)@[.06,v["y"],v["bout"][1],1])[:3]; s=abs_ex(t); d=float(REL(t[None])[2][0]); M=sur_cadre(s,d); Mi=np.linalg.inv(M); print(n,"s",s,"d",d)
    for nm,k in (("bout",v["bout"]),("coude",v["coude"]),("pivot",v["pivot"])): print("  ",nm,(Mi@rep_pene(n)@[k[0],v["y"],k[1],1])[:3])
    o,y=MV.axe_pene(v)
    for f in (0,.1,.2,.3,.5,1): R=F.matrice(o,o+y,v["angle"]*f); print("    bascule",f,(Mi@R@rep_pene(n)@[v["bout"][0],v["y"],v["bout"][1],1])[:3])
