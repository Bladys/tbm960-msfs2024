# -*- coding: utf-8 -*-
"""Meme calage que m_porte900c, departs varies ; variantes : avec ou sans horizon, ferrures libres."""
from m_porte900c import *
import m_porte900c as Q9, sys, time
rng=np.random.default_rng(3); t0=time.time()
def resv(x,var):
    g=res(x,True)
    if "h" not in var: g.pop("horizon")
    if "l" in var:
        for k in ("lame_ar","lame_mi","axe","coin"): g[k]=g[k]*.35
    return np.concatenate(list(g.values()))/2.0
for var in ("h","", "hl"):
    S=[]
    for i in range(26):
        a0=rng.uniform(-104,-84); u0=rng.uniform(4,9); v0=rng.uniform(4,16); f0=rng.uniform(330,900); t=np.array([-64,3.5,.3])-np.array([a0,u0,v0]); yaw=np.arctan2(t[2],t[0])+rng.uniform(-.1,.3); pit=np.arcsin(t[1]/np.linalg.norm(t))+rng.uniform(-.3,.1)
        x0=np.r_[a0,u0,v0,yaw,pit,rng.uniform(-.5,.3),f0,0, .5,.25,-81,1.2,-73.5,1.1,-85,1.12,-67.5,-64,1.06,-85.6,.225,1.43,0,.7,1.6,.9,.15,1.7]
        try: q=least_squares(lambda x:resv(x,var),np.clip(x0,LO+1e-6,HI-1e-6),bounds=(LO,HI),x_scale=XS,loss="soft_l1",max_nfev=160); S.append((q.cost,q.x))
        except Exception as e: pass
        if time.time()-t0>185*(1+["h","","hl"].index(var)): break
    S.sort(key=lambda t:t[0]); print("\nVARIANTE",repr(var),"couts",np.round([s[0] for s in S[:10]],1),len(S))
    for c,x in S[:2]:
        print(" cout %.1f camera a %.1f u %.1f v %.1f lacet %.2f tangage %.2f roulis %.2f f %.0f k1 %.3f"%(c,*x[:8]),"|"," ".join("%s=%.2f"%k for k in zip(NOMS,x[N:])),"| ouv %.0f pli %.1f"%(np.degrees(x[N+13]),np.degrees(np.arctan(x[N+12]))))
        print("   "," ; ".join("%s %s"%(k,np.round(v,1)) for k,v in res(x,True).items() if k in ("coin","axe","lame_ar","bord","arete","pied","haut","pli","horizon")))
    json.dump([list(map(float,s[1])) for s in S[:3]],open("cam900d_%s.json"%(var or "0"),"w"))
