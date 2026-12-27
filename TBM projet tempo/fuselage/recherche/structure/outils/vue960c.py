import sys; sys.path.insert(0,sys.argv[1])
exec(open(sys.argv[1]+"/vue960.py").read().split("best=None")[0])
from cam2 import *
pts=[p for p in pts if p[0] not in("cone","dard")]+[("cone",(0.555,0,.574),(1337.5,2163)),("dard haut",(11.281,0,1.443),(3175.5,1629.5)),("joint dard",(10.394,0,1.478),(3110,1616))]
best=None
for m in (-1,):
    for d in (12,16,22):
        for az in (15,25,35):
            for el in (4,10):
                a,e=np.radians(az),np.radians(el); pos=(5-d*np.cos(a)*np.cos(e),d*np.sin(a)*np.cos(e),1+d*np.sin(e))
                try: c,r,s=ajuste(pts,W,Hh,pos,(5,0,1),450*d,m,pk=.03,pc=.1)
                except Exception: continue
                if best is None or s.cost<best[2].cost: best=(c,r,s,m)
c,r,s,m=best; print("cout",round(s.cost,1),"f",round(c.f),"k1",round(c.k,3),"centre",round(c.cx-W/2,1),round(c.cy-Hh/2,1),"C",np.round(c.C,2),"dist",round(np.linalg.norm(c.C-np.array([5,0,1])),1))
for p,e in zip(pts,r): print(f"{p[0]:16s} {e[0]:7.1f} {e[1]:7.1f}")
pickle.dump(c.__dict__,open(sys.argv[1]+"/960c.pkl","wb"))
