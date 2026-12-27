# contour de la barre et du bout I releve sur N2PD (px 1200), ramene dans le repere de la barre (K a X = 0, X vers I, Y vers le bas)
import sys; sys.path.insert(0,".")
import numpy as np
from genou_fit import coupe_plan
b=lambda x,y:(x/2+560,y/2+980); l=lambda x,y:(x/2+270,y/2+640)
P={"K":(629,1047.5),"K2":(810,1225),"I":(1042.5,1457.5),"marche haut 1":b(485,325),"marche haut 2":b(480,370),"bord haut bras a":b(560,450),"bord haut bras b":b(900,785),"cran I a":b(912,795),"cran I b":b(925,842),"coin A":b(1000,885),"coin B":b(1062,960),"coin C":b(1010,1097),"coin D":b(960,1097),"bord bas bras a":b(470,600),"bord bas bras b":b(560,700),"plaque bas a":b(100,212),"plaque bas b":b(420,560),"trait clair a":b(20,158),"trait clair b":b(400,562),"plaque haut a":b(220,55),"plaque haut b":b(470,300),"bague laiton g":b(850,1065),"bague laiton d":b(940,1085)}
for z in (.0,.2):
    q={n:coupe_plan(p,24.2,-197.06,3.64,z) for n,p in P.items()}; ex=(q["I"]-q["K"])/np.linalg.norm(q["I"]-q["K"]); ey=np.array([-ex[1],ex[0]]); print("z",z,"K-I %.2f"%np.linalg.norm(q["I"]-q["K"]),"angle %.1f"%(np.degrees(np.arctan2(ex[1],ex[0]))+180))
    if z==.2:
        for n,p in q.items(): d=p-q["K"]; print("   %-18s X %.2f  Y %.2f   (depuis I : %.2f)"%(n,d@ex,d@ey,(p-q["I"])@ex))
