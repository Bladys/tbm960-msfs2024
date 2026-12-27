import sys; sys.path.insert(0,sys.argv[1])
import numpy as np
from camera import *
W,Hh=2058,1029
pts=[("cadre AR haut",(10.32,0,1.54),(1800,330)),("cadre AR bas",(10.37,0,1.10),(1796.5,478)),
("cadre AR gauche",(10.345,.145,1.33),(1753,390)),("cadre AR droite",(10.345,-.145,1.33),(1844,390)),
("hublot1 haut",(5.15,H(1.40),1.40),(1168,359)),("hublot1 bas",(5.15,H(1.08),1.08),(1144,444)),
("hublot2 haut",(5.76,H(1.40),1.40),(1211,359)),("hublot2 bas",(5.76,H(1.08),1.08),(1187,447)),
("charniere AV",(6.18,.35,1.565),(1290,316)),("charniere AR",(7.07,.35,1.565),(1372,316)),
("seuil AV bas",(6.12,H(.31),.31),(1217,662))]
best=None
for m in (1,-1):
    for d in (10,16,24):
        a=np.radians(22); pos=(8.5+d*np.cos(a),d*np.sin(a),1.6)
        c,r,s=fit(pts,W,Hh,pos,(8,0,1),340*d,miroir=m)
        if best is None or s.cost<best[2].cost: best=(c,r,s,m)
c,r,s,m=best; print("miroir",m,"cout",round(s.cost,2),"f",round(c.f),"C",np.round(c.C,2))
for p,e in zip(pts,r): print(f"{p[0]:18s} ecart {e[0]:6.1f} {e[1]:6.1f}")
import pickle; pickle.dump((c.f,c.C,c.R,c.cx,c.cy,c.m),open(sys.argv[1]+"/ain.pkl","wb"))
# montant avant de la porte : ligne x=6.08
for z in (.35,.6,.8,1.0,1.2,1.4,1.5): print("montant AV",z,np.round(c.proj((6.08,H(z),z)),1), " montant AR",np.round(c.proj((7.16,H(z),z)),1))
