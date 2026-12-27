import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
W,Hh=4000,2250
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
def D(x,z,e=0.): return (x,-(Y(z,x)-e),z)
hub=[("h1",5.15,1935,2004.5,1022.4,1145),("h2",5.765,1790,1858,1015,1136),("h3",6.388,1652.4,1717,1005,1125),("h4",7.0,1522.4,1582.4,994,1110)]
pts=[]
for n,a,xl,xr,yt,yb in hub:
    ym=(yt+yb)/2; dx=(yb-yt)*.0
    pts+= [(n+" AR",D(a+.1425,1.24),(xl,ym)),(n+" AV",D(a-.1425,1.24),(xr,ym)),(n+" haut",D(a,1.40),((xl+xr)/2+2,yt)),(n+" bas",D(a,1.08),((xl+xr)/2+2,yb))]
pts+=[("montant bas",(3.58,0,1.12),(2519.7,1062)),("montant haut",(4.28,0,1.49),(2335.8,941.5)),("pointe derive",(7.27,0,1.615),(1612,869)),("cone",(0.56,0,.572),(3400,1335)),("dard",(11.29,0,1.385),(797,891))]
best=None
for m in (1,-1):
    for d in (20,40,70):
        for az in (40,60,75):
            for el in (5,15,25):
                a,e=np.radians(az),np.radians(el); pos=(6-d*np.cos(a)*np.cos(e),-d*np.sin(a)*np.cos(e),1+d*np.sin(e))
                try: c,r,s=fit(pts,W,Hh,pos,(6,0,1),260*d,miroir=m)
                except Exception: continue
                if best is None or s.cost<best[2].cost: best=(c,r,s,m)
c,r,s,m=best; print("miroir",m,"cout",round(s.cost,1),"f",round(c.f),"C",np.round(c.C,2),"distance",round(np.linalg.norm(c.C-np.array([6,0,1])),1))
for p,e in zip(pts,r): print(f"{p[0]:16s} {e[0]:7.1f} {e[1]:7.1f}")
pickle.dump((c.f,c.C,c.R,c.cx,c.cy,c.m),open(sys.argv[1]+"/980.pkl","wb"))
