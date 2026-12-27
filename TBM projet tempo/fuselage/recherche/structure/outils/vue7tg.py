import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from PIL import Image, ImageDraw
W,Hh=1300,867
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
def G(x,z): return (x,Y(z,x),z)
def Dr(x,z,e=.03): return (x,-Y(z,x)+e,z)
pts=[("h2 AV",G(5.6175,1.24),(818.5,312)),("h2 AR",G(5.9025,1.24),(864.5,311)),("h2 haut",G(5.76,1.40),(842,288.5)),("h2 bas",G(5.76,1.08),(842,338)),
("h1 AR",G(5.2925,1.24),(765.5,320)),
("montant AV mi",G(6.08,.80),(899,380)),("montant AV haut",G(6.08,1.24),(895,303)),
("montant AR mi",G(7.16,.80),(1101,375)),("montant AR haut",G(7.16,1.24),(1095,300)),
("d3 centre",Dr(6.385,1.24),(941.5,334.5)),("d4 centre",Dr(6.99,1.24),(1034,322.5)),
("d3 AV",Dr(6.255,1.24),(921,335)),("d3 AR",Dr(6.515,1.24),(961.5,333)),("d4 AV",Dr(6.86,1.24),(1011,324)),("d4 AR",Dr(7.12,1.24),(1056,321)),
("seuil AV",G(6.20,.29),(916,466)),("seuil AR",G(7.05,.29),(1078,455))]
best=None
for m in (1,-1):
    for d in (5,8,12):
        for a in (80,95,110):
            aa=np.radians(a); pos=(6.0+d*np.cos(aa),d*np.sin(aa),.9)
            try: c,r,s=fit(pts,W,Hh,pos,(5.0,0,1),200*d,miroir=m)
            except Exception as e: continue
            if best is None or s.cost<best[2].cost: best=(c,r,s,m)
c,r,s,m=best; print("miroir",m,"cout",round(s.cost,2),"f",round(c.f),"C",np.round(c.C,2))
for p,e in zip(pts,r): print(f"{p[0]:18s} ecart {e[0]:6.1f} {e[1]:6.1f}")
pickle.dump((c.f,c.C,c.R,c.cx,c.cy,c.m),open(sys.argv[1]+"/7tg.pkl","wb"))
im=Image.open(sys.argv[2]).convert("RGB"); d=ImageDraw.Draw(im)
def ligne(P,col): d.line([tuple(c.proj(p)) for p in P],fill=col,width=1)
for x in (6.08,7.16): ligne([G(x,z) for z in np.linspace(.29,1.565,40)],(255,255,0))
ligne([G(x,.29) for x in np.linspace(6.08,7.16,10)],(255,255,0)); ligne([(x,.35,1.565) for x in np.linspace(6.08,7.16,10)],(255,255,0))
hy,hz=.35,1.565
def ouvre(p,th):
    a=np.radians(th); dy,dz=p[0]-hy,p[1]-hz
    return (hy+dy*np.cos(a)-dz*np.sin(a), hz+dy*np.sin(a)+dz*np.cos(a))
for th,col in ((95,(255,0,0)),(104,(0,255,0)),(112,(0,0,255))):
    for x in (6.08,7.16):
        P=[]
        for z in np.linspace(1.565,.29,40): q=ouvre((Y(z,x),z),th); P.append((x,*q))
        ligne(P,col)
    q0=[ouvre((Y(.29,x),.29),th) for x in (6.08,7.16)]; ligne([(6.08,*q0[0]),(7.16,*q0[1])],col)
im.crop((760,40,1140,560)).resize((1520,2080),Image.LANCZOS).save(sys.argv[3])
