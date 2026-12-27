import sys; sys.path.insert(0,sys.argv[1])
import numpy as np, pickle
from camera import *
from scipy.optimize import least_squares
from PIL import Image, ImageDraw
W,Hh=1300,858
xa=np.array([3.0,5.9,6.6,7.15,8.05,9.0,9.82,10.3]); fa=np.array([.96,.96,.93,.90,.763,.55,.36,.25])
def Y(z,x): return H(z)*np.interp(x,xa,fa)/.96
def G(x,z,o=0.): return (x,Y(z,x)-o,z)
def Dr(x,z,e=.0): return (x,-Y(z,x)+e,z)
P=[("g2 AV",G(5.6175,1.24),(681,243)),("g2 AR",G(5.9025,1.24),(746,232)),("g2 haut",G(5.76,1.40),(727,188)),("g2 bas",G(5.76,1.08),(703,297)),
("d3 AV",Dr(6.24,1.24),(1134,260)),("d3 AR",Dr(6.52,1.24),(1241,262)),("d3 haut",Dr(6.38,1.40),(1184,206)),("d3 bas",Dr(6.38,1.08),(1192,326)),
("d1 AV",Dr(5.01,1.24),(819,345)),("d1 AR",Dr(5.29,1.24),(882,345)),("d1 haut",Dr(5.15,1.40),(848,303)),("d1 bas",Dr(5.15,1.08),(858,395))]
CU=[([G(6.08,z) for z in np.linspace(.40,1.56,80)],[(843,116),(812,160),(800,200),(794,240),(789,290),(786,340),(784,400),(785,440),(788,480),(793,520)]),
    ([G(x,.29) for x in np.linspace(6.05,7.3,60)],[(900,631),(1000,633),(1200,637)])]
c=Cam(W,Hh,-1)
def res(q,B0):
    c.set(q,B0); r=[]
    for n,a,b in P: r+=list(c.proj(a)-np.array(b,float))
    for cur,ob in CU:
        k=np.array([c.proj(a) for a in cur])
        for o in ob: r.append(np.min(np.hypot(*(k-np.array(o,float)).T)))
    return np.array(r)
best=None
for d in (2,3,5):
    for x0 in (6.5,7.0,7.6):
        pos=(x0,d,.8); B0=base(pos,(6.0,0,1.))
        try: s=least_squares(res,[np.log(700),*pos,0,0,0],args=(B0,),loss="soft_l1",f_scale=3.,max_nfev=3000)
        except Exception as e: continue
        if best is None or s.cost<best[0].cost: best=(s,B0)
s,B0=best; r=res(s.x,B0); print("cout",round(s.cost,2),"f",round(c.f),"C",np.round(c.C,2))
for i,p in enumerate(P): print(f"{p[0]:10s} {r[2*i]:6.1f} {r[2*i+1]:6.1f}")
print("courbes",np.round(r[2*len(P):],1))
pickle.dump((c.f,c.C,c.R,c.cx,c.cy,c.m),open(sys.argv[1]+"/7rn.pkl","wb"))
im=Image.open(sys.argv[2]).convert("RGB"); d=ImageDraw.Draw(im)
def ligne(Q,col): d.line([tuple(c.proj(p)) for p in Q],fill=col,width=1)
ligne([G(6.08,z) for z in np.linspace(.29,1.565,60)],(255,0,0)); ligne([G(x,.29) for x in np.linspace(6.08,7.3,30)],(255,0,0)); ligne([(x,.35,1.565) for x in np.linspace(6.08,7.3,30)],(255,0,0))
for x in (5.38,5.45,5.50): ligne([G(x,z) for z in np.linspace(.1,1.60,60)],(255,0,255))
for x in (5.38,6.05,6.73): ligne([Dr(x,z) for z in np.linspace(.3,1.60,60)],(0,255,255))
im.crop((520,40,1300,760)).resize((1950,1800),Image.LANCZOS).save(sys.argv[3])
