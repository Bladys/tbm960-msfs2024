import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import numpy as np, os
import file_attente
import pieces_fus_porte_pilote as Q
from pieces_fus_porte_pilote import *; _n=Q._n
np.set_printoptions(precision=3,suppress=True,linewidth=170)
for n in ("PP_PENE_AR","PP_PENE_BAS"):
    v=MV.PENES[n]; t=(rep_pene(n)@[.06,v["y"],v["bout"][1],1])[:3]; s=abs_ex(t); d=float(REL(t[None])[2][0]); M=sur_cadre(s,d); Mi=np.linalg.inv(M); print(n,"s %.2f d %.3f"%(s,d)); q,w,_=au(s)
    H=habit(np.array([s]))[0]; print("  section (e,d)",H.tolist()); X=np.array([K.point(np.atleast_2d(q)+e*np.atleast_2d(w),np.array([dd]))[0] for e,dd in H]); print("  section dans le repere du boitier (y,z)",F.applique(Mi,X)[:,1:].tolist())
print("S_RECEPT",S_RECEPT,"S_CORDON",S_CORDON)
# compte des triangles par fonction
def nt(p): return sum(len(f)-2 for f in p.f)
for nom in ("porte_tole","habillage","phare","details_cadre"):
    try:
        for x in getattr(Q,nom)(): print("  tri",nom,x["nom"],nt(x["p"]))
    except Exception as ex: print("  !!",nom,repr(ex)[:200])
