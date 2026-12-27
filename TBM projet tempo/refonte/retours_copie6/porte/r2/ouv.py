# degagement de la garniture haute a l'ouverture : ancienne (assemblee) et neuve
import sys,numpy as np; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src"); import peau as K, pieces6_porte as M, pieces6_prise as PR
m=M.garniture_haut(); print("garniture entiere : jeu mini a l'ouverture (mm)",round(K.degagement(m.V),2))
e=PR.ebrasement(1); R,T=K.degagement(e.V,detail=True); f=np.isfinite(R); print("ebrasement, languette et fente : jeu mini", round(float(R[f].min()),1) if f.any() else "ne croise jamais la baie", "points concernes",int(f.sum()),"sur",len(R))
