import numpy as np, runpy, sys
m=runpy.run_path(r"H:\TBM 980\TBM 960\TBM projet tempo\travail\ail_angles.py",run_name="x")
at,arm,proj,ray,C=m["at"],m["arm"],m["proj"],m["ray"],m["C"]
print("== logement (bord avant et arriere) sur les bras du plan d'usine")
for k,uv,a in (("ext avant",(1058,1997),-165.5),("ext arriere",(1052,2004),-168.6),("int avant",(1583,2039),-167.6),("int arriere",(1584,2048.5),-170.7)):
    q=at(uv,0,arm(a)); print(f"{k:12s} bras {q[0]:.3f}  Y {q[1]:.3f}  Z {q[2]:.4f}")
print("== ligne de bord de fuite du plan fixe (carter) : exterieur (1052,2024.5) interieur (1600,2072.5)")
for k,uv,a in (("carter ext",(1052,2024.5),None),("carter int",(1601,2072.5),None)):
    for aa in (-175,-177,-179):
        q=at(uv,0,arm(aa)); print(f"{k:12s} a={aa} bras {q[0]:.3f}  Y {q[1]:.3f}  Z {q[2]:.4f}")
print("== aerofrein leve : aretes haute (bord de fuite) et basse (bord avant)")
pts={"BF ext":(1056,1981),"BA ext":(1058.5,1992),"BF int":(1585,2022.5),"BA int":(1585.5,2034.5)}
for k,uv in pts.items():
    for a in ((-165.5,-168.6) if "ext" in k else (-167.6,-170.7)):
        q=at(uv,0,arm(a)); print(f"{k:8s} a={a}: bras {q[0]:.3f} Y {q[1]:.3f} Z {q[2]:.4f}")
