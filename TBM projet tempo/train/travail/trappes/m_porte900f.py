# -*- coding: utf-8 -*-
"""Calage avec centre optique libre (la photo est une capture recadree)."""
from m_porte900e import *
import time
rng=np.random.default_rng(5); t0=time.time()
def resv(x):
    g=res(x,True); g["pp"]=(x[8:10]-np.array([640.,360.]))/500.; g["horizon"]=g["horizon"]*3; g["roulis"]=np.array([]); return np.concatenate(list(g.values()))/2.0
S=[]
for i in range(60):
    a0=rng.uniform(-104,-84); u0=rng.uniform(3,9); v0=rng.uniform(4,16); f0=rng.uniform(330,1000); t=np.array([-64,3.5,.3])-np.array([a0,u0,v0]); yaw=np.arctan2(t[2],t[0])+rng.uniform(-.5,.5); pit=np.arcsin(t[1]/np.linalg.norm(t))+rng.uniform(-.4,.3)
    x0=np.r_[a0,u0,v0,yaw,pit,rng.uniform(-.4,.4),f0,0,rng.uniform(300,1000),rng.uniform(100,600), .5,.25,-81,1.2,-73.5,1.1,-85,1.12,-67.5,-64,1.06,-85.6,.225,1.43,0,.7,1.6,.9,.15,1.7]
    try: q=least_squares(resv,np.clip(x0,LO+1e-6,HI-1e-6),bounds=(LO,HI),x_scale=XS,loss="soft_l1",max_nfev=220); S.append((q.cost,q.x))
    except Exception as e: print(e); break
    if time.time()-t0>520: break
S.sort(key=lambda t:t[0]); print("couts",np.round([s[0] for s in S[:14]],1),len(S))
vu=[]
for c,x in S:
    if any(np.abs(x[:7]-y[:7]).max()<1 for y in vu): continue
    vu.append(x)
    if len(vu)>4: break
    print(" cout %.1f camera a %.1f u %.1f v %.1f lacet %.2f tangage %.2f roulis %.2f f %.0f k1 %.3f c %.0f %.0f"%(c,*x[:10]),"|"," ".join("%s=%.2f"%k for k in zip(NOMS,x[N:])),"| ouv %.0f pli %.1f"%(np.degrees(x[N+13]),np.degrees(np.arctan(x[N+12]))))
    print("   "," ; ".join("%s %s"%(k,np.round(v,1)) for k,v in res(x,True).items() if k in ("coin","axe","lame_ar","bord","arete","pied","haut","pli","horizon")))
json.dump([list(map(float,s)) for s in vu],open("cam900f.json","w"))
