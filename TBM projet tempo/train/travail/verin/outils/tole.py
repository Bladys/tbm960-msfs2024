# tole de recentrage : coins triangules dans le repere de l'anneau (x exterieur, y le long de la douille, z avant)
from repere_anneau import *
O={  # coins lus : A = pli cote anneau ; B = pli loin de l'anneau ; T = trou ; E1, E2 = bout libre (E1 cote A, E2 cote B)
"lh4":dict(T=(679,371),E1=(690,319),E2=(716,331),R1=(661,371),R2=(687,388.5)),
"lh3":dict(T=(691,198.5),E1=(712,157),E2=(741,162),R1=(662,203.5),R2=(692,214)),
"lh1":dict(T=(742,404)),
"rh1":dict(E1=(780,497),E2=(748,515),R1=(742,453),R2=(719,480)),
}
def tri(k,vs):
    def f(p): return np.concatenate([pj(v,p)[0]-np.array(O[v][k],float) for v in vs])
    s=least_squares(f,PT["GH"]); return s.x,math.sqrt((s.fun**2).mean())
for k in ("T","E1","E2","R1","R2"):
    vs=[v for v in O if k in O[v]]; p,e=tri(k,vs); print(k,vs,"repere anneau",np.round(loc(p),2),"ecart %.1f px"%e)
    vs=[v for v in vs if v[0]=="l"]; 
    if len(vs)>1: p,e=tri(k,vs); print("    lh seulement",np.round(loc(p),2),"ecart %.1f px"%e)
