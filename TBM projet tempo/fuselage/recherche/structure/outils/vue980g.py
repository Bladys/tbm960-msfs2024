import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from cam2 import *
W,Hh=6000,3375
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
def G(x,z): return (x,Y(z,x),z)
pts=[("h1 haut",G(5.15,1.40),(4141,1661.5)),("h1 bas",G(5.15,1.08),(4127,1727)),("h1 AV",G(5.0075,1.24),(4124,1692)),("h1 AR",G(5.2925,1.24),(4153,1690)),
("h2 haut",G(5.765,1.40),(4201,1647)),("h2 bas",G(5.765,1.08),(4186,1712.5)),("h2 AV",G(5.6225,1.24),(4182.7,1680)),("h2 AR",G(5.9075,1.24),(4210.5,1676)),
("hp haut",G(6.51,1.40),(4268,1627)),("hp bas",G(6.51,1.08),(4255,1690.5)),("hp AV",G(6.3675,1.24),(4253.5,1660)),("hp AR",G(6.6525,1.24),(4279.5,1653)),
("pointe derive",(7.265,0,1.60),(4260.5,1540.5)),("COM2 pied AV",(6.794,0,1.605),(4218.5,1547)),("COM2 haut",(6.925,0,1.849),(4246,1505.5)),("COM2 fouet",(7.213,0,1.839),(4270,1502)),("KA61 pied AV",(4.876,0,1.613),(4037,1590)),("KA61 haut AV",(4.928,0,1.695),(4048,1574)),
("cone",(0.555,0,.574),(3488.5,1884)),("dard haut",(11.281,0,1.443),(4575.5,1489))]
best=None
for d in (25,45,80):
    for az in (20,35,50):
        for el in (10,25):
            a,e=np.radians(az),np.radians(el); pos=(5-d*np.cos(a)*np.cos(e),d*np.sin(a)*np.cos(e),1+d*np.sin(e))
            try: c,r,s=ajuste(pts,W,Hh,pos,(5,0,1),130*d,-1,pk=.02,pc=.1)
            except Exception: continue
            if best is None or s.cost<best[2].cost: best=(c,r,s)
c,r,s=best; print("cout",round(s.cost,1),"f",round(c.f),"k1",round(c.k,3),"C",np.round(c.C,2),"dist",round(np.linalg.norm(c.C-np.array([5,0,1])),1))
for p,e in zip(pts,r): print(f"{p[0]:16s} {e[0]:7.1f} {e[1]:7.1f}")
pickle.dump(c.__dict__,open(sys.argv[1]+"/980g.pkl","wb"))
