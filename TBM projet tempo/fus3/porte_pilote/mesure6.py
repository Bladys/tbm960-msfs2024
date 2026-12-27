import sys; sys.path.insert(0,"C:/Users/Rays/AppData/Local/Temp/claude/s/422729026642/scratchpad/fus3/porte_pilote/src")
import numpy as np, file_attente
import cotes_fuselage as F, tolerie as T, trous_fus_porte_pilote as TR
k,C=F.trou("pilote"); C=T.direct(T.serre(C,.1,.1)); C1=T.direct(F.trou("pilote")[1])
def signe(P,C): d=T.distance(P,C); return np.where(T.dedans(P,C),-d,d)          # negatif : dans le trou de la porte
for n,l in (("HAUTE",(1.545,1.535,1.526,1.52)),("BASSE",(1.435,1.425,1.417,1.41))):
    for p1 in l:
        c=list(TR.CHARNIERES[n]); c[2]=p1; TR.CHARNIERES[n]=tuple(c); q=np.linspace(-TR.DEMI,TR.DEMI,9); P=T.Carte(85).flanc(TR.plan_ay(n,[(p1,v) for v in q])); H=[C1,T.Carte(85).flanc(TR.plan_ay(n,[(p1,v) for v in q]))]
        r=TR.reunion(C1,TR.contour(n)); print(n,p1,"signe du bord arriere",np.round(signe(P,C1),4),"reunion",None if r is None else len(r))
