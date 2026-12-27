import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from scipy.optimize import least_squares
from PIL import Image, ImageDraw
W,Hh=1300,867
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
def G(x,z): return (x,Y(z,x),z)
P=[("h1 AV",G(5.0075,1.24),(510.5,289)),("h1 AR",G(5.2925,1.24),(564,294)),("h1 haut",G(5.15,1.40),(528,252.5)),("h1 bas",G(5.15,1.08),(549,336)),
("h2 AV",G(5.6175,1.24),(621.5,298)),("h2 AR",G(5.9025,1.24),(658.5,301)),("h2 haut",G(5.76,1.40),(634,271)),("h2 bas",G(5.76,1.08),(652,344)),
("pil haut AV",G(4.49,1.41),(350,226)),("pil coude AR",G(4.80,.99),(471,347)),("pil bas AR",G(4.67,.61),(446,462)),("pil bas",G(4.36,.42),(340,536)),
("charn AR",(7.07,.35,1.565),(765,272))]
CU=[([G(6.08,z) for z in np.linspace(.29,1.5,60)],[(690,310),(697,350),(702,400),(700,450),(698,490)]),
    ([G(7.16,z) for z in np.linspace(.29,1.5,60)],[(801,330),(807,380),(808,430),(803,470)])]
c=Cam(W,Hh,-1)
def res(q,B0,tout=False):
    c.set(q,B0); r=[]
    for n,a,b in P: r+=list(c.proj(a)-np.array(b,float))
    for cur,ob in CU:
        k=np.array([c.proj(a) for a in cur])
        for o in ob: r.append(np.min(np.hypot(*(k-np.array(o,float)).T)))
    return np.array(r)
best=None
for d in (4,6,9):
    for a in (120,140,155):
        aa=np.radians(a); pos=(5.0+d*np.cos(aa),d*np.sin(aa),1.2); B0=base(pos,(5.6,.5,1.))
        try: s=least_squares(res,[np.log(150*d),*pos,0,0,0],args=(B0,),loss="soft_l1",f_scale=3.,max_nfev=3000)
        except Exception as e: continue
        if best is None or s.cost<best[0].cost: best=(s,B0)
s,B0=best; r=res(s.x,B0); print("cout",round(s.cost,2),"f",round(c.f),"C",np.round(c.C,2))
for i,p in enumerate(P): print(f"{p[0]:14s} {r[2*i]:6.1f} {r[2*i+1]:6.1f}")
print("courbes",np.round(r[2*len(P):],1))
pickle.dump((c.f,c.C,c.R,c.cx,c.cy,c.m),open(sys.argv[1]+"/7tc.pkl","wb"))
im=Image.open(sys.argv[2]).convert("RGB"); d=ImageDraw.Draw(im)
def ligne(Q,col): d.line([tuple(c.proj(p)) for p in Q],fill=col,width=1)
for x in (6.08,7.16): ligne([G(x,z) for z in np.linspace(.29,1.565,40)],(255,0,0))
ligne([G(x,.29) for x in np.linspace(6.08,7.16,10)],(255,0,0)); ligne([(x,.35,1.565) for x in np.linspace(6.08,7.16,10)],(255,0,0))
hy,hz=.35,1.565
def ouvre(p,th):
    a=np.radians(th); dy,dz=p[0]-hy,p[1]-hz
    return (hy+dy*np.cos(a)-dz*np.sin(a), hz+dy*np.sin(a)+dz*np.cos(a))
for th,col in ((95,(255,0,0)),(104,(0,255,0)),(112,(0,0,255))):
    for x in (6.08,7.16):
        Q=[]
        for z in np.linspace(1.565,.29,40): q=ouvre((Y(z,x),z),th); Q.append((x,*q))
        ligne(Q,col)
    q0=[ouvre((Y(.29,x),.29),th) for x in (6.08,7.16)]; ligne([(6.08,*q0[0]),(7.16,*q0[1])],col)
im.crop((560,0,1010,540)).resize((1575,1890),Image.LANCZOS).save(sys.argv[3])
