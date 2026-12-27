import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_prise as PR
from collections import Counter
for c in(1,-1):
    m=PR.ebrasement(c); T=m.triangles(); V=m.V*25.4
    E=Counter(tuple(sorted((a,b))) for f in T.tolist() for a,b in((f[0],f[1]),(f[1],f[2]),(f[2],f[0]))); S=PR._M["S",c]; ct=S.c
    for (a,b),n in E.items():
        if n>1: continue
        q,h=K.vers_carte(m.V[[a,b]]); l,d=ct.proche(q)
        if abs(d).min()>.4 and (-h).max()<49 or (abs(d).max()>.4 and abs(d).min()<.4 ): print(c,a,b,"l",l.round(2),"w",(-d).round(2),"prof",(-h).round(2), "P",V[a].round(3),V[b].round(3))
    print("l bloc",S.l[S.ia-1:S.ia+1],S.l[S.ib:S.ib+2])
