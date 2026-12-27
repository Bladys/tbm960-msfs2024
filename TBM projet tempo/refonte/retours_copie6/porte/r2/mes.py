import sys; sys.path.insert(0,"H:/TBM 980/TBM 960/TBM projet tempo/refonte/porte6/src")
import numpy as np, peau as K, pieces6_prise as PR, pieces6_fente as PF
for c in(1,-1):
    m,l,x,n=PR._ordinaire(c); S=PR.Languette(c); PR._M["S",c]=S
    print("cote",c,"dm",S.dm.min().round(1),S.dm.max().round(1),"L",K.C("vitre_porte" if c>0 else "vitre_droite").longueur_mm)
    for X in (range(180,520,40) if c>0 else range(1560,1840,40)):
        lx=np.interp(X,np.sort(S.x[S.ia-1:S.ib+2]),S.l[S.ia-1:S.ib+2]); j=int(np.clip(round(lx-S.lg[0]),0,len(S.lg)-1)); print(X,"D pour w=2,5,8,12,16,20:",[round(float(np.interp(w,np.maximum.accumulate(S.W[:,j]),S.D[:,j])),1) for w in(2,5,8,12,16,20)],"Wmax",S.W[:,j].max().round(1),"fin",S.W[-1,j].round(1))
print(PR.mesures())
