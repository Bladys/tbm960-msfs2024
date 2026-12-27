import sys; sys.dont_write_bytecode=True; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src/poste/sieges/src")
import numpy as np, sans_blender, construire as K, essai_voisins as E, pose_masque as PM, croise as X
from essai_uv import uv
K.finitions(); C=X.triangles([l for n in K.masques() if n.nom=="SIE_023_01" for l in n.lots])
for cote,z in ((1,"coque|COQ_PAROI_G"),(-1,"coque|COQ_PAROI_D")):
    V=E.voisin(z,cote); p,ia,ib=X._perce(C,V); q,ja,jb=X._perce(V,C); t=np.unique(np.r_[ib,ja]); W=V[t]; c=uv(W.reshape(-1,3)).reshape(-1,3,3); print(z,len(t),"triangles de paroi touches")
    k=c[...,0].max(1)<160
    for x in c[k][:24]: print("   ", " | ".join("%6.1f %6.1f %5.1f"%tuple(y) for y in x))
    P=uv(np.r_[p,q]); P=P[P[:,0]<160]; print("   points u %.1f..%.1f v %.1f..%.1f w %.1f..%.1f"%tuple(f(P[:,i]) for i in range(3) for f in (np.min,np.max)))
