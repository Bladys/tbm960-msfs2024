import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
W,Hh=5464,3643
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
def G(x,z): return (x,Y(z,x),z)
pts=[("h1 haut",G(5.15,1.40),(2722,1763.2)),("h1 bas",G(5.15,1.08),(2708.8,1916.2)),("h1 AV",G(5.0075,1.24),(2703,1841)),("h1 AR",G(5.2925,1.24),(2743.5,1844)),
("h2 haut",G(5.765,1.40),(2801.5,1758)),("h2 bas",G(5.765,1.08),(2789.7,1904.4)),("h2 AV",G(5.6225,1.24),(2787.6,1832)),("h2 AR",G(5.9075,1.24),(2820.6,1832)),
("hp haut",G(6.51,1.40),(2891.2,1746.2)),("hp bas",G(6.51,1.08),(2879.4,1887)),("hp AV",G(6.3675,1.24),(2881,1817.6)),("hp AR",G(6.6525,1.24),(2908.2,1820.6)),
("pointe derive",(7.265,0,1.60),(2806.8,1584.7)),("COM2 pied AV",(6.794,0,1.605),(2752.4,1579.4)),("COM2 haut",(6.925,0,1.849),(2806.2,1486.2)),("KA61 pied",(4.876,0,1.613),(2490.6,1578)),("KA61 haut",(4.928,0,1.695),(2513.5,1545)),
("cone",(0.555,0,.574),(1346,2163)),("dard",(11.285,0,1.42),(3172,1628))]
best=None
for m in (1,-1):
    for d in (15,25,40,60):
        for az in (15,25,35,50):
            for el in (0,8,16):
                a,e=np.radians(az),np.radians(el); pos=(5-d*np.cos(a)*np.cos(e),d*np.sin(a)*np.cos(e),1+d*np.sin(e))
                try: c,r,s=fit(pts,W,Hh,pos,(5,0,1),380*d,miroir=m)
                except Exception: continue
                if best is None or s.cost<best[2].cost: best=(c,r,s,m)
c,r,s,m=best; print("miroir",m,"cout",round(s.cost,1),"f",round(c.f),"C",np.round(c.C,2),"distance",round(np.linalg.norm(c.C-np.array([5,0,1])),1))
for p,e in zip(pts,r): print(f"{p[0]:16s} {e[0]:7.1f} {e[1]:7.1f}")
pickle.dump((c.f,c.C,c.R,c.cx,c.cy,c.m),open(sys.argv[1]+"/960.pkl","wb"))
