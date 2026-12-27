import sys,numpy as np; Q="H:/TBM 980/TBM 960/TBM projet tempo/refonte/retours_copie6/porte/"; sys.path[:0]=[Q+"src6"]
import peau as K,pieces6_porte as PO
for c in (1,-1):
    f=PO.fente_air(c); q=f.a(f.stations(6)); print("fente",c,"au bord de porte mm",(-K.C("porte_pilote").proche(q*[c,1])[1]).min().round(1),"a la glace",abs(K.C("vitre_porte" if c>0 else "vitre_droite").proche(q)[1]).min().round(1))
m,D=PO.plaque(); print(m.V.shape,[ (d["nom"],d["l"],d["h"]) for d in D],PO._M["plaque"][0].shape)
